from django.urls import path, include
from django.contrib.auth import views as auth_views
from rest_framework.routers import DefaultRouter
from . import views

# API Router Setup
router = DefaultRouter()
router.register(r'posts', views.PostViewSet, basename='api-post')

urlpatterns = [
    # REST API Routes
    path('api/', include(router.urls)),
    
    # Frontend Routes
    path('', views.PostListView.as_view(), name='home'),
    path('post/new/', views.PostCreateView.as_view(), name='post_create'),
    path('post/<slug:slug>/', views.PostDetailView.as_view(), name='post_detail'),
    path('post/<slug:slug>/edit/', views.PostUpdateView.as_view(), name='post_update'),
    path('post/<slug:slug>/delete/', views.PostDeleteView.as_view(), name='post_delete'),
    path('post/<int:pk>/comment/', views.AddCommentView.as_view(), name='post_comment'),
    path('post/<int:pk>/like/', views.PostLikeToggle.as_view(), name='post_like'),
    path('post/<int:pk>/bookmark/', views.PostBookmarkToggle.as_view(), name='post_bookmark'),
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
