from django.contrib import admin

from .models import Education, Experience, Resume, Skill


admin.site.register(Resume)
admin.site.register(Experience)
admin.site.register(Education)
admin.site.register(Skill)
