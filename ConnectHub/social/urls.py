from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
urlpatterns=[
 path('',views.feed,name='feed'), path('register/',views.register,name='register'),
 path('login/',auth_views.LoginView.as_view(template_name='registration/login.html'),name='login'),
 path('logout/',auth_views.LogoutView.as_view(),name='logout'),
 path('post/new/',views.create_post,name='create_post'), path('post/<int:pk>/edit/',views.edit_post,name='edit_post'), path('post/<int:pk>/delete/',views.delete_post,name='delete_post'),
 path('post/<int:pk>/like/',views.toggle_like,name='toggle_like'), path('post/<int:pk>/save/',views.toggle_bookmark,name='toggle_bookmark'), path('post/<int:pk>/comment/',views.add_comment,name='add_comment'), path('comment/<int:pk>/delete/',views.delete_comment,name='delete_comment'),
 path('profile/edit/',views.edit_profile,name='edit_profile'), path('profile/<str:username>/',views.profile,name='profile'), path('profile/<str:username>/follow/',views.toggle_follow,name='toggle_follow'), path('profile/<str:username>/<str:kind>/',views.connections,name='connections'),
 path('search/',views.search_users,name='search_users'), path('saved/',views.saved_posts,name='saved_posts'), path('notifications/',views.notifications,name='notifications'), path('messages/',views.inbox,name='inbox'), path('messages/<str:username>/',views.conversation,name='conversation'), path('story/new/',views.create_story,name='create_story'), path('story/<int:pk>/',views.view_story,name='view_story'),
]
