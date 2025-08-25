from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, User
from publications.models import School, Department, Staff

class Command(BaseCommand):
    help = "Create FACULTY & RESEARCH_COORDINATOR groups, sample users and staff."

    def handle(self, *args, **kwargs):
        faculty_group, _ = Group.objects.get_or_create(name='FACULTY')
        coord_group, _ = Group.objects.get_or_create(name='RESEARCH_COORDINATOR')

        # Users
        u, _ = User.objects.get_or_create(username='faculty1', defaults={'first_name':'Alice','last_name':'Faculty'})
        u.set_password('pass1234'); u.save(); faculty_group.user_set.add(u)

        u2, _ = User.objects.get_or_create(username='coordinator1', defaults={'first_name':'Bob','last_name':'Coordinator','is_staff':True})
        u2.set_password('pass1234'); u2.is_staff = True; u2.save(); coord_group.user_set.add(u2)

        sch, _ = School.objects.get_or_create(name='MIT Manipal')
        dep, _ = Department.objects.get_or_create(school=sch, name='CSE')

        Staff.objects.get_or_create(staff_id='MAHE001', defaults={
            'user': u, 'first_name':'Alice','last_name':'Faculty','email':'alice@example.com',
            'school': sch, 'department': dep
        })

        self.stdout.write(self.style.SUCCESS('Bootstrap complete.'))
