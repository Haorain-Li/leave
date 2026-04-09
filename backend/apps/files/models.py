from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL


class FileUpload(models.Model):
    """文件上传模型"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='uploaded_files', verbose_name='上传用户')
    file = models.FileField('文件', upload_to='uploads/%Y/%m/%d/')
    filename = models.CharField('文件名', max_length=255)
    content_type = models.CharField('文件类型', max_length=100)
    size = models.PositiveIntegerField('文件大小')
    created_at = models.DateTimeField('上传时间', auto_now_add=True)

    class Meta:
        verbose_name = '文件上传'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.filename