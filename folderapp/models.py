from django.db import models
from django.utils import timezone

#

class Folder(models.Model):
    folder_id = models.IntegerField(verbose_name='收藏夹id', blank=True, default=1000, unique=True)

    name = models.CharField(verbose_name='收藏夹名', max_length=20)

    video_num = models.IntegerField(verbose_name='视频数', blank=True, default=0)

    is_open = models.BooleanField(verbose_name='公开', blank=True, default=True)

    created_at = models.DateTimeField(verbose_name='创建时间', blank=True, default=timezone.now)

    description = models.TextField(verbose_name='简介', blank=True, default='', max_length=100)

    def __str__(self):
        return f"{self.name}"

class Video(models.Model):
    folder = models.ForeignKey(
        Folder,
        on_delete=models.CASCADE,
        verbose_name='收藏夹'
    )

    BV_id = models.CharField(verbose_name='BV号', max_length=12)
    title = models.CharField(verbose_name='视频标题', blank=True, max_length=128)
    uploader = models.CharField(verbose_name='UP主名称', blank=True, max_length=16)
    cover_url = models.CharField(verbose_name='封面URL', blank=True)

    uploader_uid = models.BigIntegerField(verbose_name='UP主UID', blank=True, default=0)

    def __str__(self):
        return f"{self.title}"
