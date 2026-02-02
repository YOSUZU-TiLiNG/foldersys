from django.shortcuts import render, redirect
from django import forms
from .models import Folder, Video
from .forms import FolderForm, VideoForm
from django.utils import timezone
import requests
from django.db.models import Q
from django.contrib import messages

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "123456"

# 登录页面
def login(request):
    error_message = ""

    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            request.session['is_admin'] = True
            return redirect('index')
        else:
            error_message = "用户名或密码错误"

    return render(request, 'login.html', {'error_message': error_message})

# 登出页面
def logout(request):
    request.session.flush()
    return redirect('login')

# ====以下是已登录====

# 检查登录
def check_login(request):
    return request.session.get('is_admin', False)

# 主页
def index(request):
    if not check_login(request):
        return redirect('login')
    return render(request,'index.html')

# 重定向到默认收藏夹页面
def folder_list_redirect(request):
    if not check_login(request):
        return redirect('login')
    return redirect('/folder/0')

# 浏览收藏夹页面
def folder_list(request, folder_id):
    if not check_login(request):
        return redirect('login')

    folders = Folder.objects.all().order_by('folder_id')
    folder = Folder.objects.get(folder_id=folder_id)
    videos = folder.video_set.all().order_by('-id')
    keyword = ''

    # 关键词查询
    keyword = request.GET.get('keyword', '').strip()
    if keyword:
        videos = videos.filter(
            Q(title__contains=keyword) | Q(uploader__contains=keyword)
        )

    return render(request, 'folder_list.html', {
        'folders': folders,
        'folder_id': folder_id,
        'videos': videos,
        'keyword': keyword
    })

# 新建收藏夹页面
def add_folder(request):
    if not check_login(request):
        return redirect('login')

    if request.method == 'POST':
        form = FolderForm(request.POST)
        if form.is_valid():
            # 新建收藏夹
            folder_id_list = Folder.objects.all().order_by('-folder_id').values_list('folder_id', flat=True).all()
            new_folder_id = folder_id_list[0] + 2

            new_folder = Folder(
                name=form.cleaned_data['name'],
                is_open=form.cleaned_data['is_open'],
                description=form.cleaned_data['description'],
                folder_id=new_folder_id
            )
            new_folder.save()
            return redirect('folder_list_redirect')
    else:
        form = FolderForm()

    return render(request, 'add_folder.html', {'form': form})

# 通过BV号获取相关数据Func
def get_info(BV_id):
    default_data = {
        'title': '',
        'uploader': '',
        'cover_url': '',
        'uploader_uid': 0,
    }
    try:
        # 简单请求头
        BILIBILI_UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0 Safari/537.36'
        res = requests.get(
            f"https://api.bilibili.com/x/web-interface/view?bvid={BV_id}",
            headers={
                'User-Agent': BILIBILI_UA,
                'Referer': 'https://www.bilibili.com/'
            },
            timeout=8
        )
        data = res.json()

        # 请求失败
        if data["code"] != 0:
            return default_data

        video_data = data["data"]
        owner_data = video_data.get("owner", {})

        return {
            'title': video_data.get("title", ""),
            'uploader': owner_data.get("name", ""),
            'cover_url': video_data.get("pic", ""),
            'uploader_uid': owner_data.get("mid", 0),
        }
    except:
        return False

# 添加视频页面
def add_video(request, folder_id):
    if not check_login(request):
        return redirect('login')

    if request.method == 'POST':
        form = VideoForm(request.POST)
        if form.is_valid():
            # 新建视频
            new_BV_id = form.cleaned_data['BV_id']
            if get_info(new_BV_id):
                new_info = get_info(new_BV_id)
                new_video = Video(
                    folder=Folder.objects.get(folder_id=folder_id),
                    BV_id=new_BV_id,
                    title=new_info['title'],
                    uploader=new_info['uploader'],
                    cover_url=new_info['cover_url'],
                    uploader_uid=new_info['uploader_uid'],
                )
                new_video.save()
                # 更新收藏夹视频数
                folder = Folder.objects.get(folder_id=folder_id)
                folder.video_num = folder.video_set.count()
                folder.save()
                return redirect('folder_list', folder_id=folder_id)
            else:
                return render(request, 'error.html', {'content': '在通过BV号获取数据的途中出现错误'})
    else:
        form = VideoForm()

    return render(request, 'add_video.html', {'form': form, 'folder_id': folder_id})

# 修改收藏夹
def edit_folder(request, folder_id):
    if not check_login(request):
        return redirect('login')

    try:
        folder = Folder.objects.get(folder_id=folder_id)
    except Folder.DoesNotExist:
        messages.error(request, "收藏夹不存在！")
        return redirect('folder_list_redirect')

    if request.method == 'POST':
        form = FolderForm(request.POST)
        if form.is_valid():
            # 修改收藏夹
            folder.name=form.cleaned_data['name']
            folder.is_open=form.cleaned_data['is_open']
            folder.description=form.cleaned_data['description']
            folder.save()
            if folder_id == 0:
                folder.name = '默认收藏夹'
                folder.save()
                return render(request, 'error.html', {'content': '不允许修改默认收藏夹的名称'})
            return redirect('folder_list', folder_id=folder_id)
    else:
        form = FolderForm(
            initial={
                'name': folder.name,
                'is_open': folder.is_open,
                'description': folder.description
            }
        )

    return render(request, 'edit_folder.html', {'form': form})

# 删除收藏夹
def delete_folder(request, folder_id):
    if not check_login(request):
        return redirect('login')

    if folder_id == 0:
        return render(request, 'error.html', {'content': '不允许删除默认收藏夹'})

    delete_success = False
    try:
        folder = Folder.objects.get(folder_id=folder_id)
        folder.delete()
        delete_success = True
    except Folder.DoesNotExist:
        delete_success = False

    if delete_success:
        return redirect('folder_list_redirect')
    else:
        return redirect('folder_list', folder_id=folder_id)

# 删除视频
def delete_video(request, folder_id, video_pk):
    if not check_login(request):
        return redirect('login')

    delete_success = False
    try:
        video = Video.objects.get(pk=video_pk, folder__folder_id=folder_id)
        video.delete()
        delete_success = True
    except Video.DoesNotExist:
        delete_success = False

    if delete_success:
        # 更新收藏夹视频数
        folder = Folder.objects.get(folder_id=folder_id)
        folder.video_num = folder.video_set.count()
        folder.save()
        return redirect('folder_list', folder_id=folder_id)
    else:
        print("删除视频错误")
        return redirect('folder_list', folder_id=folder_id)

def homepage(request):
    if not check_login(request):
        return redirect('login')
    return render(request, 'homepage.html')
