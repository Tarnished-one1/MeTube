from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.views.decorators.http import require_POST 
from django.db.models import F
from django.http import HttpResponseBadRequest
from .forms import VideoForm, CommentForm
from .models import Video, Reaction, Comment, CommentReaction
from django.contrib import messages
from django.db.models import Sum


def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {"form": form})


@login_required
def home(request):
    user = request.user
    videos = Video.objects.all()
    return render(request, "tube/homepage.html", {"user": user, 'videos': videos})


@login_required
def profile(request, username):
    User = get_user_model()
    profile_user = get_object_or_404(User, username=username)
    videos = Video.objects.filter(uploader=profile_user).order_by("-uploaded_at")
    total_views = videos.aggregate(total_sum=Sum('views'))['total_sum'] or 0
    return render(request, 'tube/profile.html', {"profile_user": profile_user, "videos": videos, "total_views": total_views})


@login_required
def upload(request):
    if request.method == 'POST':
        form = VideoForm(request.POST, request.FILES)
        if form.is_valid():
            video = form.save(commit=False)
            video.uploader = request.user
            video.save()
            return redirect('watch', pk=video.pk)
    else:
        form = VideoForm()
    return render(request, 'tube/upload.html', {'form': form})


@login_required
def edit_video(request, pk):
    video = get_object_or_404(Video, pk=pk)

    if video.uploader != request.user:
        messages.error(request, "not your video you cannot edit someone else property")
        return redirect('home')
    
    if request.method == "POST":
        form = VideoForm(request.POST, request.FILES, instance=video)
        if form.is_valid():
            video = form.save(commit=False)
            video.save()
            return redirect('watch', pk=video.pk)
        else:
            return redirect('home')
    else:
        form = VideoForm(instance=video)
    return render(request, 'tube/video_edit.html', {"form": form})


@login_required
def delete_video(request, pk):
    video = get_object_or_404(Video, pk=pk)
    if video.uploader != request.user:
        messages.error(request, "trying to delete someone else property is against the terms of this platform")
        return redirect('home')

    if request.method == 'POST':
        video.delete()
        return redirect('home')
    else:
        return render(request, 'tube/video-delete.html', {"video": video})

def watch(request, pk):
    video = get_object_or_404(Video, pk=pk)
    Video.objects.filter(pk=pk).update(views=F('views') + 1)
    video.refresh_from_db(fields=['views'])
    comments = list(video.comments.select_related('user').order_by('created_at'))
    by_id = {c.pk: c for c in comments}
    roots = []
    for c in comments:
        c.children = []
    for c in comments:
        if c.parent_id:
            by_id[c.parent_id].children.append(c)
        else:
            roots.append(c)

    return render(request, 'tube/watch.html', {
        'video': video,
        'likes': video.reactions.filter(value=Reaction.LIKE).count(),
        'dislike': video.reactions.filter(value=Reaction.DISLIKE).count(),
        'roots': roots,
        'form': CommentForm(),
    })


@login_required
@require_POST
def react(request, pk):
    video = get_object_or_404(Video, pk=pk)
    if request.POST.get('value') not in ('1', '-1'):
        return HttpResponseBadRequest()
    value = int(request.POST['value'])

    reaction, created = Reaction.objects.get_or_create(
        user=request.user, video=video, defaults={'value': value})
    if not created:
        if reaction.value == value:
            reaction.delete()
        else:
            reaction.value = value
            reaction.save()
    return redirect('watch', pk=pk)


@login_required
@require_POST
def add_comment(request, pk):
    video = get_object_or_404(Video, pk=pk)
    form = CommentForm(request.POST)

    parent_id = request.POST.get('parent')

    if form.is_valid():
        comment = form.save(commit=False)
        comment.user = request.user
        comment.video = video

        if parent_id:
            comment.parent = get_object_or_404(Comment, pk=parent_id, video=video)
        comment.save()

    return redirect('watch', pk=pk)


@login_required
def edit_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    if comment.user != request.user:
        messages.error(request, "not your comment you cannot edit someone else property")
        return redirect('watch', pk=comment.video_id)
    
    if request.method == 'POST':
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
        return redirect('watch', pk=comment.video_id)

    return redirect('watch', pk=comment.video_id)


@login_required
def delete_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    video_id = comment.video_id 

    if comment.user != request.user:
        messages.error(request, "trying to delete someone else property is against the terms of this platform")
        return redirect('watch', pk=video_id)

    if request.method != 'POST':
        return redirect('watch', pk=video_id)

    if comment.replies.exists():
        comment.deleted = 'True'
        comment.text = ''
        comment.save(update_fields=['deleted', 'text'])
    else:
        comment.delete()

    return redirect('watch', pk=video_id)



@login_required
@require_POST
def react_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    if request.POST.get('value') not in ('1', '-1'):
        return HttpResponseBadRequest()
    value = int(request.POST['value'])

    reaction, created = CommentReaction.objects.get_or_create(
        user=request.user, comment=comment, defaults={'value': value})
    if not created:
        if reaction.value == value:
            reaction.delete()
        else:
            reaction.value = value
            reaction.save()
    return redirect('watch', pk=comment.video_id)