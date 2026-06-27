"""
Views for the AI SQL Generator.
Handles all HTTP requests and orchestrates the SQL generation pipeline.
"""

import os
import json
import csv
import time
from io import StringIO

from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from dotenv import load_dotenv
from openai import OpenAI

from .models import QueryHistory
from .prompts import build_sql_prompt, build_explain_prompt, build_optimization_prompt
from .validator import validate_sql
from .executor import execute_query, get_table_schema

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
)


def call_llm(prompt: str, max_tokens: int = 500) -> str:
    """Call the OpenAI API and return the text response."""
    response = client.chat.completions.create(
        model="openai/gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=max_tokens,
        temperature=0,
    )
    return response.choices[0].message.content.strip()


# ──────────────────────────────────────────────
# Page Views
# ──────────────────────────────────────────────

def home(request):
    """Render the main query interface."""
    history = QueryHistory.objects.filter(is_successful=True).order_by('-created_at')[:10]
    return render(request, 'generator/home.html', {'history': history})


def history_page(request):
    """Render the full query history page."""
    history = QueryHistory.objects.all().order_by('-created_at')
    return render(request, 'generator/history.html', {'history': history})


def dashboard_page(request):
    """Render the analytics dashboard."""
    total_queries = QueryHistory.objects.count()
    successful = QueryHistory.objects.filter(is_successful=True).count()
    failed = total_queries - successful
    success_rate = round((successful / total_queries * 100), 1) if total_queries else 0

    avg_time = 0
    if total_queries > 0:
        from django.db.models import Avg
        avg_obj = QueryHistory.objects.aggregate(Avg('execution_time'))
        avg_time = round(avg_obj.get('execution_time__avg') or 0, 4)

    # Most asked question (rough approximation)
    most_asked = None
    if total_queries > 0:
        most_asked = QueryHistory.objects.order_by('-created_at').first()

    context = {
        'total_queries': total_queries,
        'successful': successful,
        'failed': failed,
        'success_rate': success_rate,
        'avg_time': avg_time,
        'most_asked': most_asked,
    }
    return render(request, 'generator/dashboard.html', context)


# ──────────────────────────────────────────────
# API Endpoints
# ──────────────────────────────────────────────

@csrf_exempt
@require_http_methods(["POST"])
def generate_sql(request):
    """
    Main endpoint: receives a question, generates SQL, validates, executes, returns results.
    POST body (JSON): { "question": "..." }
    """
    try:
        body = json.loads(request.body)
        question = body.get('question', '').strip()
    except (json.JSONDecodeError, AttributeError):
        return JsonResponse({'error': 'Invalid JSON body.'}, status=400)

    if not question:
        return JsonResponse({'error': 'Question cannot be empty.'}, status=400)

    history_entry = QueryHistory(question=question)

    try:
        # Step 1: Build prompt & call LLM
        prompt = build_sql_prompt(question)
        raw_sql = call_llm(prompt, max_tokens=400)

        # Step 2: Validate SQL
        validation = validate_sql(raw_sql)
        if not validation['is_valid']:
            history_entry.generated_sql = raw_sql
            history_entry.is_successful = False
            history_entry.error_message = validation['error']
            history_entry.save()
            return JsonResponse({
                'error': validation['error'],
                'raw_sql': raw_sql,
            }, status=400)

        clean_sql = validation['cleaned_sql']

        # Step 3: Execute query
        result = execute_query(clean_sql)

        # Step 4: Save to history
        history_entry.generated_sql = clean_sql
        history_entry.execution_time = result['execution_time']
        history_entry.row_count = result['row_count']
        history_entry.is_successful = result['success']
        if not result['success']:
            history_entry.error_message = result['error']
        history_entry.save()

        if not result['success']:
            return JsonResponse({
                'error': result['error'],
                'sql': clean_sql,
            }, status=400)

        return JsonResponse({
            'sql': clean_sql,
            'columns': result['columns'],
            'rows': result['rows'],
            'row_count': result['row_count'],
            'execution_time': result['execution_time'],
            'history_id': history_entry.id,
        })

    except Exception as e:
        history_entry.is_successful = False
        history_entry.error_message = str(e)
        history_entry.save()
        return JsonResponse({'error': f'Unexpected error: {str(e)}'}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def explain_sql(request):
    """
    Endpoint: explains a SQL query in plain English.
    POST body (JSON): { "sql": "..." }
    """
    try:
        body = json.loads(request.body)
        sql = body.get('sql', '').strip()
    except (json.JSONDecodeError, AttributeError):
        return JsonResponse({'error': 'Invalid JSON body.'}, status=400)

    if not sql:
        return JsonResponse({'error': 'SQL cannot be empty.'}, status=400)

    try:
        prompt = build_explain_prompt(sql)
        explanation = call_llm(prompt, max_tokens=200)
        return JsonResponse({'explanation': explanation})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def optimize_sql(request):
    """
    Endpoint: returns optimization suggestions for a SQL query.
    POST body (JSON): { "sql": "..." }
    """
    try:
        body = json.loads(request.body)
        sql = body.get('sql', '').strip()
    except (json.JSONDecodeError, AttributeError):
        return JsonResponse({'error': 'Invalid JSON body.'}, status=400)

    if not sql:
        return JsonResponse({'error': 'SQL cannot be empty.'}, status=400)

    try:
        prompt = build_optimization_prompt(sql)
        raw_response = call_llm(prompt, max_tokens=300)

        # Try to parse as JSON array
        try:
            suggestions = json.loads(raw_response)
            if not isinstance(suggestions, list):
                suggestions = [raw_response]
        except json.JSONDecodeError:
            suggestions = [raw_response]

        return JsonResponse({'suggestions': suggestions})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["GET"])
def schema_view(request):
    """
    Endpoint: returns the live database schema for the ER diagram viewer.
    """
    result = get_table_schema()
    return JsonResponse(result)


@require_http_methods(["GET"])
def export_csv(request, history_id):
    """
    Endpoint: re-runs a historical query and exports results as CSV.
    GET /export/<history_id>/
    """
    try:
        entry = QueryHistory.objects.get(id=history_id, is_successful=True)
    except QueryHistory.DoesNotExist:
        return HttpResponse('Query not found.', status=404)

    result = execute_query(entry.generated_sql)
    if not result['success']:
        return HttpResponse(f'Error re-running query: {result["error"]}', status=500)

    # Build CSV in memory
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(result['columns'])
    writer.writerows(result['rows'])

    response = HttpResponse(output.getvalue(), content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="query_{history_id}_results.csv"'
    return response
