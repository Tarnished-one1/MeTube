from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.views.decorators.http import require_POST 
from django.db.models import F
from django.http import HttpResponseBadRequest
from .forms import VideoForm, CommentForm
from .models import Video, Reaction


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


def watch(request, pk):
    video = get_object_or_404(Video, pk=pk)
    Video.objects.filter(pk=pk).update(views=F('views') + 1)
    video.refresh_from_db(fields=['views'])
    return render(request, 'tube/watch.html', {
        'video': video,
        'likes': video.reactions.filter(value=Reaction.LIKE).count(),
        'dislike': video.reactions.filter(value=Reaction.DISLIKE).count(),
        'comments': video.comments.select_related('user'),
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
    if form.is_valid():
        comment = form.save(commit=False)
        comment.user = request.user
        comment.video = video
        comment.save()
    return redirect('watch', pk=pk)

