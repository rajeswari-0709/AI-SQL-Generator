from django.db import models


class QueryHistory(models.Model):
    question = models.TextField()
    generated_sql = models.TextField()
    execution_time = models.FloatField(default=0.0)  # in seconds
    row_count = models.IntegerField(default=0)
    is_successful = models.BooleanField(default=True)
    error_message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Query Histories'

    def __str__(self):
        return f"{self.question[:50]} — {self.created_at.strftime('%Y-%m-%d %H:%M')}"
