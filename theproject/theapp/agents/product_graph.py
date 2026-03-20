from .models import Product
import random


def find_products_for_need(need):

    if not need:
        return []

    need = need.lower()

    products = Product.objects.filter(is_active=True)

    matches = []

    for product in products:

        if product.category.lower() in need:
            matches.append(product)

    return matches[:5]


def find_competitors(product):

    if not product.competitors:
        return []

    return Product.objects.filter(name__in=product.competitors)


def get_random_product():

    products = Product.objects.filter(is_active=True)

    if not products:
        return None

    return random.choice(products)