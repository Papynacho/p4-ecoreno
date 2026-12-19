from django.contrib import admin

from demandes.models import Client, Demande

admin.site.register(Client)
admin.site.register(Demande)
