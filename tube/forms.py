from django import forms
from .models import Video, Comment

class VideoForm(forms.ModelForm):
    class Meta:
        model = Video
        fields = ['title', 'description', 'video', 'thumbnail']

    def clean_video(self):
        file = self.cleaned_data['video']
        if file.size > 100 * 1024 * 1024:
            raise forms.ValidationError('video must be under 100 MB')
        return file


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['text']