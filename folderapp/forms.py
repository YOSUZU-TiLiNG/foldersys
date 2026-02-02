from django import forms
from .models import Folder, Video

#
class FolderForm(forms.Form):
    name = forms.CharField(
        label='名称(必填)',
        max_length=20,
        initial='',
        error_messages = {
            'required': '请输入收藏夹名',
            'max_length': '不超过20个字符'
        }
    )
    is_open = forms.ChoiceField(
        label='是否公开',
        required=False,
        choices=[(True, '公开'), (False, '私密')],
        initial=True,
    )
    description = forms.CharField(
        label='简介',
        max_length=100,
        required=False,
        widget=forms.Textarea(attrs={'style': 'resize: none', 'rows': 5}),
        initial='',
        error_messages={
            'max_length': '不超过100个字符'
        }
    )

#
class VideoForm(forms.Form):
    BV_id = forms.CharField(
        label='BV号(必填)',
        max_length=12,
        initial='',
        error_messages = {
            'required': '请输入BV号',
            'max_length': '不超过12个字符'
        }
    )
