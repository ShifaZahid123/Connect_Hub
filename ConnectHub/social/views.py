from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.utils import timezone
from .forms import RegisterForm, ProfileForm, PostForm, CommentForm, MessageForm, StoryForm
from .models import Profile, Post, Comment, Like, Follow, Bookmark, Notification, Message, Story

def register(request):
    if request.user.is_authenticated: return redirect('feed')
    form=RegisterForm(request.POST or None)
    if request.method=='POST' and form.is_valid():
        user=form.save(); Profile.objects.get_or_create(user=user)
        messages.success(request,'Your account is ready. Please log in to continue.')
        return redirect('login')
    return render(request,'registration/register.html',{'form':form})

@login_required
def feed(request):
    posts=Post.objects.select_related('author','author__profile').prefetch_related('likes','comments__author')
    liked_ids=set(Like.objects.filter(user=request.user).values_list('post_id',flat=True))
    saved_ids=set(Bookmark.objects.filter(user=request.user).values_list('post_id',flat=True))
    stories=Story.objects.filter(expires_at__gt=timezone.now()).select_related('author','author__profile')
    suggestions=User.objects.exclude(pk=request.user.pk).exclude(follower_links__follower=request.user).select_related('profile')[:5]
    return render(request,'social/feed.html',{'posts':posts,'liked_ids':liked_ids,'saved_ids':saved_ids,'comment_form':CommentForm(),'stories':stories,'suggestions':suggestions})

@login_required
def create_post(request):
    form=PostForm(request.POST or None,request.FILES or None)
    if request.method=='POST' and form.is_valid():
        post=form.save(commit=False); post.author=request.user; post.save(); messages.success(request,'Your post is live!'); return redirect('feed')
    return render(request,'social/post_form.html',{'form':form,'heading':'Create a post','subtitle':'A good moment deserves to be shared.'})

@login_required
def edit_post(request,pk):
    post=get_object_or_404(Post,pk=pk,author=request.user); form=PostForm(request.POST or None,request.FILES or None,instance=post)
    if request.method=='POST' and form.is_valid(): form.save(); messages.success(request,'Post updated.'); return redirect('profile',username=request.user.username)
    return render(request,'social/post_form.html',{'form':form,'heading':'Edit your post'})

@login_required
@require_POST
def delete_post(request,pk):
    get_object_or_404(Post,pk=pk,author=request.user).delete(); messages.success(request,'Post deleted.'); return redirect(request.POST.get('next') or 'profile',username=request.user.username) if request.POST.get('next')!='feed' else redirect('feed')

@login_required
@require_POST
def toggle_like(request,pk):
    post=get_object_or_404(Post,pk=pk); obj,created=Like.objects.get_or_create(post=post,user=request.user)
    if created and post.author!=request.user: Notification.objects.create(recipient=post.author,actor=request.user,verb='liked your post',post=post)
    elif not created: obj.delete()
    return redirect(request.POST.get('next') or 'feed')

@login_required
@require_POST
def toggle_bookmark(request,pk):
    post=get_object_or_404(Post,pk=pk); obj,created=Bookmark.objects.get_or_create(post=post,user=request.user)
    if not created: obj.delete()
    return redirect(request.POST.get('next') or 'feed')

@login_required
@require_POST
def add_comment(request,pk):
    post=get_object_or_404(Post,pk=pk); form=CommentForm(request.POST)
    if form.is_valid():
        c=form.save(commit=False); c.post=post; c.author=request.user; c.save()
        if post.author!=request.user: Notification.objects.create(recipient=post.author,actor=request.user,verb='commented on your post',post=post)
    return redirect(request.POST.get('next') or 'feed')

@login_required
@require_POST
def delete_comment(request,pk):
    c=get_object_or_404(Comment,pk=pk,author=request.user); c.delete(); return redirect(request.POST.get('next') or 'feed')

@login_required
def profile(request,username):
    person=get_object_or_404(User,username=username); profile_obj,_=Profile.objects.get_or_create(user=person)
    posts=person.posts.select_related('author').prefetch_related('likes','comments'); is_following=Follow.objects.filter(follower=request.user,following=person).exists()
    return render(request,'social/profile.html',{'person':person,'profile_obj':profile_obj,'posts':posts,'is_following':is_following,'followers_count':person.follower_links.count(),'following_count':person.following_links.count(),'liked_ids':set(Like.objects.filter(user=request.user).values_list('post_id',flat=True))})

@login_required
def edit_profile(request):
    profile_obj,_=Profile.objects.get_or_create(user=request.user); form=ProfileForm(request.POST or None,request.FILES or None,instance=profile_obj,initial={'first_name':request.user.first_name,'last_name':request.user.last_name})
    if request.method=='POST' and form.is_valid(): form.save(); messages.success(request,'Profile updated.'); return redirect('profile',username=request.user.username)
    return render(request,'social/profile_form.html',{'form':form})

@login_required
@require_POST
def toggle_follow(request,username):
    person=get_object_or_404(User,username=username)
    if person!=request.user:
        rel,created=Follow.objects.get_or_create(follower=request.user,following=person)
        if created: Notification.objects.create(recipient=person,actor=request.user,verb='started following you')
        else: rel.delete()
    return redirect('profile',username=username)

@login_required
def connections(request,username,kind):
    person=get_object_or_404(User,username=username)
    users=User.objects.filter(follower_links__following=person).select_related('profile') if kind=='followers' else User.objects.filter(following_links__follower=person).select_related('profile')
    return render(request,'social/connections.html',{'person':person,'users':users,'kind':kind})

@login_required
def search_users(request):
    q=request.GET.get('q','').strip(); users=User.objects.filter(Q(username__icontains=q)|Q(first_name__icontains=q)|Q(last_name__icontains=q)).exclude(pk=request.user.pk).select_related('profile')[:40] if q else []
    return render(request,'social/search.html',{'users':users,'query':q})

@login_required
def saved_posts(request):
    posts=Post.objects.filter(bookmarks__user=request.user).select_related('author','author__profile').prefetch_related('likes','comments__author')
    return render(request,'social/feed.html',{'posts':posts,'liked_ids':set(Like.objects.filter(user=request.user).values_list('post_id',flat=True)),'saved_ids':set(Bookmark.objects.filter(user=request.user).values_list('post_id',flat=True)),'comment_form':CommentForm(),'page_title':'Saved posts'})

@login_required
def notifications(request):
    items=request.user.notifications.select_related('actor','actor__profile','post')[:80]
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return render(request,'social/notifications.html',{'items':items})

@login_required
def inbox(request):
    peers=User.objects.filter(Q(sent_messages__receiver=request.user)|Q(received_messages__sender=request.user)).distinct().select_related('profile')
    return render(request,'social/inbox.html',{'peers':peers})

@login_required
def conversation(request,username):
    other=get_object_or_404(User,username=username)
    qs=Message.objects.filter(Q(sender=request.user,receiver=other)|Q(sender=other,receiver=request.user)).select_related('sender','receiver')
    if request.method=='POST':
        form=MessageForm(request.POST)
        if form.is_valid(): m=form.save(commit=False); m.sender=request.user; m.receiver=other; m.save(); return redirect('conversation',username=username)
    else: form=MessageForm()
    qs.filter(sender=other,is_read=False).update(is_read=True)
    return render(request,'social/conversation.html',{'other':other,'chat_messages':qs,'form':form})

@login_required
def create_story(request):
    form=StoryForm(request.POST or None,request.FILES or None)
    if request.method=='POST' and form.is_valid(): s=form.save(commit=False); s.author=request.user; s.save(); messages.success(request,'Your story is live for 24 hours.'); return redirect('feed')
    return render(request,'social/post_form.html',{'form':form,'heading':'Add a story','subtitle':'Stories disappear after 24 hours.'})

@login_required
def view_story(request,pk):
    story=get_object_or_404(Story,pk=pk,expires_at__gt=timezone.now())
    return render(request,'social/story.html',{'story':story})
