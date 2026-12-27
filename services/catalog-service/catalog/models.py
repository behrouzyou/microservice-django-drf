from ckeditor.fields import RichTextField
from django.db import models


class Base(models.Model):
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
    class Meta:
        abstract = True

class Category(Base):
    name = models.CharField(max_length=100,unique=True)
    slug = models.SlugField(max_length=100,unique=True)
    
    
    
class Product(Base):
    category = models.ForeignKey(Category,on_delete=models.PROTECT,related_name='products')
    name = models.CharField(max_length=200)
    description = RichTextField(blank=True)
    price = models.IntegerField()
    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    