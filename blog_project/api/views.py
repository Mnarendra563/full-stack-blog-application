from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.views import generic, View
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.utils.text import slugify
from django.db.models import Q
from rest_framework import viewsets
from .forms import CustomUserCreationForm, PostForm, CommentForm
from .models import Post, Comment
from .serializers import PostSerializer

class RegisterView(generic.CreateView):
    form_class = CustomUserCreationForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('login')

class PostListView(generic.CreateView):
    model = Post
    template_name = 'home.html'
    context_object_name = 'posts'
    paginate_by = 6
    
    def get_queryset(self):
        queryset = Post.objects.filter(status='published').order_by('-created_at')
        
        query = self.request.GET.get('q')
        category = self.request.GET.get('category')
        
        if query:
            queryset = queryset.filter(Q(title__icontains=query) | Q(content__icontains=query))
        if category:
            queryset = queryset.filter(category__slug=category)
            
        # If no search or category filter is applied, exclude the top 3 posts from the main feed 
        # because they will be shown in the featured sections.
        if not query and not category:
            top_post_ids = Post.objects.filter(status='published').order_by('-created_at').values_list('id', flat=True)[:3]
            queryset = queryset.exclude(id__in=top_post_ids)
            
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Fetch the top 3 posts for the featured sections
        query = self.request.GET.get('q')
        category = self.request.GET.get('category')
        
        if not query and not category and context['page_obj'].number == 1:
            top_posts = Post.objects.filter(status='published').order_by('-created_at')[:3]
            if len(top_posts) > 0:
                context['featured_post'] = top_posts[0]
            if len(top_posts) > 1:
                context['sub_featured_posts'] = top_posts[1:]
        return context

class PostDetailView(generic.DetailView):
    model = Post
    template_name = 'post_detail.html'
    context_object_name = 'post'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment_form'] = CommentForm()
        # Check if user has liked/bookmarked for the UI
        if self.request.user.is_authenticated:
            context['has_liked'] = self.object.likes.filter(id=self.request.user.id).exists()
            context['has_bookmarked'] = self.object.bookmarks.filter(id=self.request.user.id).exists()
        return context

class PostCreateView(LoginRequiredMixin, UserPassesTestMixin, generic.CreateView):
    model = Post
    form_class = PostForm
    template_name = 'post_form.html'
    
    def test_func(self):
        return self.request.user.groups.filter(name__in=['Administrator', 'Editor']).exists()

    def form_valid(self, form):
        form.instance.author = self.request.user
        # Auto-generate slug from title if not provided (though models say it's required, we can set it here)
        form.instance.slug = slugify(form.instance.title)
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('post_detail', kwargs={'slug': self.object.slug})

class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, generic.UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'post_form.html'

    def test_func(self):
        post = self.get_object()
        is_author = self.request.user == post.author
        is_admin = self.request.user.groups.filter(name='Administrator').exists()
        return is_author or is_admin

    def get_success_url(self):
        return reverse_lazy('post_detail', kwargs={'slug': self.object.slug})

class PostDeleteView(LoginRequiredMixin, UserPassesTestMixin, generic.DeleteView):
    model = Post
    template_name = 'post_confirm_delete.html'
    success_url = reverse_lazy('home')

    def test_func(self):
        post = self.get_object()
        is_author = self.request.user == post.author
        is_admin = self.request.user.groups.filter(name='Administrator').exists()
        return is_author or is_admin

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

class PostLikeToggle(LoginRequiredMixin, View):
    def post(self, request, pk):
        post = get_object_or_404(Post, pk=pk)
        if post.likes.filter(id=request.user.id).exists():
            post.likes.remove(request.user)
        else:
            post.likes.add(request.user)
        return redirect('post_detail', slug=post.slug)

class PostBookmarkToggle(LoginRequiredMixin, View):
    def post(self, request, pk):
        post = get_object_or_404(Post, pk=pk)
        if post.bookmarks.filter(id=request.user.id).exists():
            post.bookmarks.remove(request.user)
        else:
            post.bookmarks.add(request.user)
        return redirect('post_detail', slug=post.slug)

# --- DRF API VIEWS ---
class PostViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint that allows published posts to be viewed.
    Using ReadOnlyModelViewSet because we only want to expose GET requests publicly.
    """
    queryset = Post.objects.filter(status='published').order_by('-created_at')
    serializer_class = PostSerializer
