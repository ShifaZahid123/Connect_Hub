from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profile, Post, Comment, Message, Story

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]
    def clean_email(self):
        email=self.cleaned_data['email'].lower()
        if User.objects.filter(email__iexact=email).exists(): raise forms.ValidationError("This email is already registered.")
        return email

class ProfileForm(forms.ModelForm):
    first_name=forms.CharField(max_length=150, required=False)
    last_name=forms.CharField(max_length=150, required=False)
    class Meta:
        model=Profile; fields=["first_name","last_name","bio","avatar","website","location"]
        widgets={"bio":forms.Textarea(attrs={"rows":3,"placeholder":"Tell people a little about yourself..."})}
    def save(self, commit=True):
        profile=super().save(commit=False); profile.user.first_name=self.cleaned_data['first_name']; profile.user.last_name=self.cleaned_data['last_name']
        if commit: profile.user.save(); profile.save()
        return profile

class PostForm(forms.ModelForm):
    class Meta:
        model=Post; fields=["caption","image"]
        widgets={"caption":forms.Textarea(attrs={"rows":3,"placeholder":"Share a thought, a moment, or a story..."})}

class CommentForm(forms.ModelForm):
    class Meta:
        model=Comment; fields=["body"]
        widgets={"body":forms.TextInput(attrs={"placeholder":"Add a comment...","autocomplete":"off"})}

class MessageForm(forms.ModelForm):
    class Meta:
        model=Message; fields=["body"]
        widgets={"body":forms.TextInput(attrs={"placeholder":"Write a message...","autocomplete":"off"})}

class StoryForm(forms.ModelForm):
    class Meta:
        model=Story; fields=["image","caption"]
