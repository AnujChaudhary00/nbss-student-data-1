"""Creates WordPress draft posts via XML-RPC."""
from wordpress_xmlrpc import Client, WordPressPost
from wordpress_xmlrpc.methods.posts import NewPost

from app.config import settings


def create_draft(title: str, body: str, tags: list = None) -> int:
    """Returns WordPress post ID of the created draft."""
    client = Client(
        settings.wordpress_url,
        settings.wordpress_user,
        settings.wordpress_password,
    )
    post = WordPressPost()
    post.title = title
    post.content = body
    post.post_status = "draft"
    if tags:
        post.terms_names = {"post_tag": tags}
    return client.call(NewPost(post))
