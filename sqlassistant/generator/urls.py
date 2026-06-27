from django.urls import path
from . import views

urlpatterns = [
    # Pages
    path('', views.home, name='home'),
    path('history/', views.history_page, name='history'),
    path('dashboard/', views.dashboard_page, name='dashboard'),

    # API endpoints
    path('api/generate/', views.generate_sql, name='generate_sql'),
    path('api/explain/', views.explain_sql, name='explain_sql'),
    path('api/optimize/', views.optimize_sql, name='optimize_sql'),
    path('api/schema/', views.schema_view, name='schema_view'),
    path('export/<int:history_id>/', views.export_csv, name='export_csv'),
]
