# 📚 Complete Code Explanation

This document provides a detailed, file-by-file, and line-by-line breakdown of the Blog Management System. It explains **why** every file was created and **what** every line of code does.

---

## 1. Project Configuration Files

### `blog_project/settings.py`
**Why we created it:** This is the master configuration file for the entire Django project. It dictates database connections, installed applications, security settings, and file paths.

```python
# ... (Standard Django imports and BASE_DIR setup)

# INSTALLED_APPS tells Django which components to load. 
INSTALLED_APPS = [
    'django.contrib.admin',      # The built-in admin panel
    'django.contrib.auth',       # Built-in authentication system (users, groups, permissions)
    'django.contrib.contenttypes', # Core framework that tracks all installed models
    'django.contrib.sessions',   # Manages user sessions (keeping users logged in)
    'django.contrib.messages',   # Flash messages (e.g., "Post saved successfully")
    'django.contrib.staticfiles',# Handles CSS, JS, and Images
    
    # Third-party apps
    'rest_framework',            # Django REST Framework (DRF) for building the API
    
    # Our custom apps
    'blog_project.api',          # Our main application handling the blog logic
]

# Tell Django to use our custom user model instead of the default one.
# Format: 'app_name.ModelName'
AUTH_USER_MODEL = 'api.CustomUser'

# When a user successfully logs in, automatically redirect them to the home page (the '/' URL).
LOGIN_REDIRECT_URL = '/'
# When a user logs out, redirect them back to the home page.
LOGOUT_REDIRECT_URL = '/'

# ... (Database settings default to SQLite3)

# Static files (CSS, JavaScript, Images)
STATIC_URL = 'static/'       # The URL prefix for static files (e.g., localhost:8000/static/style.css)
STATIC_ROOT = BASE_DIR / 'staticfiles' # Where static files are collected for production deployment

# Media files (User Uploads like Blog Post Images)
MEDIA_URL = 'media/'         # The URL prefix for user-uploaded files
MEDIA_ROOT = BASE_DIR / 'media' # The physical folder on the server where uploaded files are saved
```

### `blog_project/urls.py`
**Why we created it:** This is the Master Router. When a user requests a URL from your server, Django checks this file first to know where to send them.

```python
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # If the URL is localhost:8000/admin/, send the request to Django's built-in Admin app.
    path('admin/', admin.site.urls),
    
    # If the URL is anything else (denoted by the empty string ''), forward the request 
    # to our custom 'api' app's urls.py file for further processing.
    path('', include('blog_project.api.urls')),
]

# During local development (DEBUG=True), tell Django how to serve media files (images).
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

---

## 2. The Application Files (`blog_project/api/`)

### `api/models.py`
**Why we created it:** This file defines the Database Schema. We write Python classes, and Django translates them into SQL Database Tables.

```python
from django.db import models
from django.contrib.auth.models import AbstractUser

# 1. We inherit from AbstractUser to create our own User table.
# This allows us to add custom fields to users later (e.g., bio, avatar) without breaking Django auth.
class CustomUser(AbstractUser):
    pass

# 2. Category Model: Groups posts (e.g., "Technology", "Health").
class Category(models.Model):
    name = models.CharField(max_length=100) # A text field for the category name.
    slug = models.SlugField(unique=True)    # A URL-friendly version of the name (e.g., "tech-news"). Must be unique.

    def __str__(self):
        return self.name # When Django prints this object, show its name.

# 3. Tag Model: Specific keywords attached to a post (e.g., "python", "django").
class Tag(models.Model):
    name = models.CharField(max_length=50)
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.name

# 4. Post Model: The core article.
class Post(models.Model):
    # Choices for the 'status' field. (Database Value, Human-Readable Label).
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('published', 'Published'),
    )
    
    title = models.CharField(max_length=200) # The title of the blog post.
    slug = models.SlugField(unique=True)     # URL-friendly identifier for the post.
    # ForeignKey links this Post to a specific CustomUser. CASCADE means if user dies, post dies.
    author = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='posts')
    content = models.TextField()             # Main body of the article.
    featured_image = models.ImageField(upload_to='blog_images/', blank=True, null=True) # Optional image upload.
    # SET_NULL means if a Category is deleted, the post remains but category becomes NULL.
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='posts')
    # ManyToManyField: A post can have many tags, and a tag can belong to many posts.
    tags = models.ManyToManyField(Tag, blank=True, related_name='posts')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft')
    # Connects CustomUser to Post for likes/bookmarks without needing a separate model.
    likes = models.ManyToManyField(CustomUser, related_name='liked_posts', blank=True)
    bookmarks = models.ManyToManyField(CustomUser, related_name='bookmarked_posts', blank=True)
    created_at = models.DateTimeField(auto_now_add=True) # Set timestamp on creation.
    updated_at = models.DateTimeField(auto_now=True)     # Update timestamp on save.

    class Meta:
        ordering = ['-created_at'] # Default query ordering: newest posts first.

    def __str__(self):
        return self.title

    def total_likes(self):
        return self.likes.count() # Helper to quickly get the number of likes.

# 5. Comment Model: Feedback on posts.
class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='comments')
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at'] # Oldest comments first.

    def __str__(self):
        return f'Comment by {self.author.username} on {self.post.title}'
```

### `api/forms.py`
**Why we created it:** To generate HTML forms automatically from our Models and handle secure data validation.

```python
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, Post, Comment

# 1. Custom Registration Form
class CustomUserCreationForm(UserCreationForm):
    # We explicitly declare email and make it required.
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = CustomUser # Link to our CustomUser model.
        fields = ('username', 'email') # Display these fields (password is automatic).

# 2. Form for Creating/Editing Posts
class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        # Fields the user is allowed to fill out (author is excluded because we set it automatically).
        fields = ['title', 'content', 'featured_image', 'category', 'tags', 'status']
        # Widgets inject custom HTML attributes. Here we add Bootstrap's 'form-control'.
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'tags': forms.SelectMultiple(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }

# 3. Form for leaving comments
class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Write a comment...'}),
        }
```

### `api/views.py`
**Why we created it:** Views act as the "brain". They fetch data from the database, apply business logic, and send it to HTML templates.

```python
# ... imports ...

# 1. Registration View (Generic CreateView handles saving the user automatically)
class RegisterView(generic.CreateView):
    form_class = CustomUserCreationForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('login') # Redirect here on success.

# 2. Home Page / List View
class PostListView(generic.ListView):
    model = Post
    template_name = 'home.html'
    context_object_name = 'posts' # Variable name used in HTML loops.
    paginate_by = 6 # Django splits the results into pages of 6.
    
    # We override get_queryset to apply filtering/searching.
    def get_queryset(self):
        queryset = Post.objects.filter(status='published').order_by('-created_at')
        
        # Grab search query from URL (?q=keyword)
        query = self.request.GET.get('q')
        if query:
            # Q objects allow OR logic: Title contains query OR content contains query.
            queryset = queryset.filter(Q(title__icontains=query) | Q(content__icontains=query))
            
        return queryset

# 3. Reading a single Post
class PostDetailView(generic.DetailView):
    model = Post
    template_name = 'post_detail.html'
    context_object_name = 'post'

    # get_context_data sends extra variables to the HTML template.
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment_form'] = CommentForm() # Send an empty comment form.
        if self.request.user.is_authenticated:
            # Check if user liked/bookmarked to show correct button state.
            context['has_liked'] = self.object.likes.filter(id=self.request.user.id).exists()
            context['has_bookmarked'] = self.object.bookmarks.filter(id=self.request.user.id).exists()
        return context

# 4. Creating a Post
# LoginRequiredMixin: Forces user to be logged in.
# UserPassesTestMixin: Runs 'test_func' to verify permission.
class PostCreateView(LoginRequiredMixin, UserPassesTestMixin, generic.CreateView):
    model = Post
    form_class = PostForm
    template_name = 'post_form.html'
    
    def test_func(self):
        # Only Admins and Editors can create posts.
        return self.request.user.groups.filter(name__in=['Administrator', 'Editor']).exists()

    # Intercept the form before saving to DB.
    def form_valid(self, form):
        form.instance.author = self.request.user # Force author to be logged-in user.
        form.instance.slug = slugify(form.instance.title) # Auto-generate URL slug.
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('post_detail', kwargs={'slug': self.object.slug})

# 5. Adding a Comment (Standard View handling POST)
class AddCommentView(LoginRequiredMixin, View):
    def post(self, request, pk):
        post = get_object_or_404(Post, pk=pk)
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
        return redirect('post_detail', slug=post.slug)

# 6. Django REST Framework API ViewSet
class PostViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Exposes a JSON API endpoint for published posts (GET only).
    """
    queryset = Post.objects.filter(status='published').order_by('-created_at')
    serializer_class = PostSerializer
```

### `api/urls.py`
**Why we created it:** Maps specific URL paths to the Views we just created.

```python
from django.urls import path, include
from django.contrib.auth import views as auth_views
from rest_framework.routers import DefaultRouter
from . import views

# 1. API Router Setup (DRF)
router = DefaultRouter()
# Automatically generates /api/posts/ endpoints.
router.register(r'posts', views.PostViewSet, basename='api-post')

urlpatterns = [
    # DRF JSON endpoints
    path('api/', include(router.urls)),
    
    # Frontend Pages
    path('', views.PostListView.as_view(), name='home'),
    path('post/new/', views.PostCreateView.as_view(), name='post_create'),
    path('post/<slug:slug>/', views.PostDetailView.as_view(), name='post_detail'),
    path('post/<slug:slug>/edit/', views.PostUpdateView.as_view(), name='post_update'),
    path('post/<slug:slug>/delete/', views.PostDeleteView.as_view(), name='post_delete'),
    
    # Interactions (Buttons)
    path('post/<int:pk>/comment/', views.AddCommentView.as_view(), name='post_comment'),
    path('post/<int:pk>/like/', views.PostLikeToggle.as_view(), name='post_like'),
    path('post/<int:pk>/bookmark/', views.PostBookmarkToggle.as_view(), name='post_bookmark'),
    
    # Authentication
    path('register/', views.RegisterView.as_view(), name='register'),
    # Use Django's built-in Login/Logout views for security.
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
```

### `api/serializers.py`
**Why we created it:** To convert Django Database Models (Python Objects) into standard JSON strings for the REST API.

```python
from rest_framework import serializers
from .models import Post

class PostSerializer(serializers.ModelSerializer):
    # StringRelatedField tells DRF to output the string name instead of the database ID.
    author = serializers.StringRelatedField()
    category = serializers.StringRelatedField()
    tags = serializers.StringRelatedField(many=True) # many=True because a post has multiple tags.

    class Meta:
        model = Post
        # Explicitly define which fields are exposed in the API payload.
        fields = ['id', 'title', 'slug', 'author', 'content', 'category', 'tags', 'status', 'created_at']
```

### `api/management/commands/setup_roles.py`
**Why we created it:** Automation. This script creates our security groups and assigns fine-grained database permissions to them so we don't have to manually click through the Admin Panel.

```python
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from blog_project.api.models import Post, Category, Tag

class Command(BaseCommand):
    help = 'Creates the default groups/roles and assigns permissions.'

    def handle(self, *args, **options):
        # Create or fetch Groups
        admin_group, _ = Group.objects.get_or_create(name='Administrator')
        editor_group, _ = Group.objects.get_or_create(name='Editor')
        viewer_group, _ = Group.objects.get_or_create(name='Viewer')

        # Get ContentTypes (how Django tracks models internally for permissions)
        post_ct = ContentType.objects.get_for_model(Post)
        category_ct = ContentType.objects.get_for_model(Category)
        tag_ct = ContentType.objects.get_for_model(Tag)

        # Administrator gets full CRUD on all models
        all_perms = Permission.objects.filter(content_type__in=[post_ct, category_ct, tag_ct])
        for perm in all_perms:
            admin_group.permissions.add(perm)

        # Editor gets Add/Change/Delete/View ONLY for posts.
        editor_perms = Permission.objects.filter(
            content_type=post_ct,
            codename__in=['add_post', 'change_post', 'delete_post', 'view_post']
        )
        for perm in editor_perms:
            editor_group.permissions.add(perm)

        # Viewer gets View ONLY for posts.
        viewer_perms = Permission.objects.filter(
            content_type=post_ct,
            codename__in=['view_post']
        )
        for perm in viewer_perms:
            viewer_group.permissions.add(perm)

        self.stdout.write(self.style.SUCCESS('Successfully created roles and assigned permissions.'))
```
