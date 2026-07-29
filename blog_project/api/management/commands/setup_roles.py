from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from blog_project.api.models import Post, Category, Tag

class Command(BaseCommand):
    help = 'Creates the default groups/roles and assigns permissions.'

    def handle(self, *args, **kwargs):
        # 1. Get or Create Groups
        admin_group, _ = Group.objects.get_or_create(name='Administrator')
        editor_group, _ = Group.objects.get_or_create(name='Editor')
        viewer_group, _ = Group.objects.get_or_create(name='Viewer')

        # 2. Get Content Types for our models
        post_ct = ContentType.objects.get_for_model(Post)
        category_ct = ContentType.objects.get_for_model(Category)
        tag_ct = ContentType.objects.get_for_model(Tag)

        # 3. Fetch Permissions
        # Post Permissions
        add_post = Permission.objects.get(codename='add_post', content_type=post_ct)
        change_post = Permission.objects.get(codename='change_post', content_type=post_ct)
        delete_post = Permission.objects.get(codename='delete_post', content_type=post_ct)
        view_post = Permission.objects.get(codename='view_post', content_type=post_ct)

        # Category/Tag Permissions
        add_category = Permission.objects.get(codename='add_category', content_type=category_ct)
        add_tag = Permission.objects.get(codename='add_tag', content_type=tag_ct)

        # 4. Assign Permissions to Groups
        # Admin gets everything (but typically superusers bypass this anyway, assigning explicitly is good practice)
        admin_group.permissions.add(add_post, change_post, delete_post, view_post, add_category, add_tag)
        
        # Editor can add, change, and view posts, but cannot delete posts or manage categories
        editor_group.permissions.add(add_post, change_post, view_post)
        
        # Viewer only gets view permissions
        viewer_group.permissions.add(view_post)

        self.stdout.write(self.style.SUCCESS('Successfully created roles and assigned permissions.'))
