from django import template
from ..models import MenuItem
from django.urls import resolve

register = template.Library()

@register.simple_tag(takes_context=True)
def draw_menu(context, menu_name):
    request = context['request']
    current_url = request.path
    menu_items = MenuItem.objects.filter(menu_name=menu_name)

    def get_menu_structure(items, parent=None):
        return [
            {
                'item': item,
                'children': get_menu_structure(items, parent=item)
            }
            for item in items.filter(parent=parent)
        ]

    menu_structure = get_menu_structure(menu_items)

    def mark_active(menu_structure):
        for item in menu_structure:
            item['active'] = current_url == item['item'].url or (
                item['item'].named_url and resolve(current_url).url_name == item['item'].named_url
            )
            mark_active(item['children'])

    mark_active(menu_structure)
    return menu_structure
