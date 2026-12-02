from datetime import timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from accounts.models import UserProfile
from categories.models import Category
from notifications.models import Notification
from tasks.models import Task


def seed_demo_workspace(reset=False, stdout=None):
    """
    Populates demo accounts, trip/task categories, 12 sample tasks, and notifications.
    If reset=True, clears existing categories/tasks/notifications before re-seeding.
    """
    def log(msg):
        if stdout:
            stdout.write(msg)

    if reset:
        Task.objects.all().delete()
        Category.objects.all().delete()
        Notification.objects.all().delete()

    # 1. Create Demo User & Admin User
    demo_user, _ = User.objects.get_or_create(
        username='demo',
        defaults={
            'email': 'demo@taskflow.dev',
            'first_name': 'Alex',
            'last_name': 'Rivera',
            'is_staff': False,
        },
    )
    demo_user.email = 'demo@taskflow.dev'
    demo_user.first_name = 'Alex'
    demo_user.last_name = 'Rivera'
    demo_user.set_password('demo123')
    demo_user.save()

    profile, _ = UserProfile.objects.get_or_create(user=demo_user)
    profile.role = 'Trip & Project Planner'
    profile.bio = 'Demo workspace pre-loaded with trip itineraries, deadlines, and Kanban tasks.'
    profile.save()

    admin_user, _ = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@taskflow.dev',
            'first_name': 'Admin',
            'last_name': 'Staff',
            'is_staff': True,
            'is_superuser': True,
        },
    )
    admin_user.is_staff = True
    admin_user.is_superuser = True
    admin_user.set_password('admin123')
    admin_user.save()

    # 2. Categories
    category_specs = [
        {
            'name': 'Travel Planning',
            'slug': 'travel-planning',
            'color': '#3b82f6',
            'icon': 'Plane',
            'description': 'Flights, rail passes, airport transfers, and route itineraries',
        },
        {
            'name': 'Hotel & Stays',
            'slug': 'hotel-stays',
            'color': '#8b5cf6',
            'icon': 'Building',
            'description': 'Boutique accommodations, check-in schedules, and reservations',
        },
        {
            'name': 'Packing & Gear',
            'slug': 'packing-gear',
            'color': '#10b981',
            'icon': 'Luggage',
            'description': 'Luggage checklist, electronics, adapters, and travel documents',
        },
        {
            'name': 'Activities & Tours',
            'slug': 'activities-tours',
            'color': '#f59e0b',
            'icon': 'Compass',
            'description': 'Museum passes, guided excursions, and dining reservations',
        },
        {
            'name': 'Budget & Insurance',
            'slug': 'budget-insurance',
            'color': '#ec4899',
            'icon': 'Shield',
            'description': 'Travel insurance policy, currency cards, and expense limits',
        },
    ]

    categories = {}
    for spec in category_specs:
        cat, _ = Category.objects.get_or_create(
            slug=spec['slug'],
            defaults=spec,
        )
        categories[spec['slug']] = cat

    # 3. Tasks (12 rich dummy tasks across statuses, priorities, and completion dates)
    now = timezone.now()
    today = now.date()

    tasks_spec = [
        # Completed tasks spread across last 7 days for Weekly Velocity chart
        {
            'title': 'Book round-trip Tokyo flight tickets',
            'description': 'Compare non-stop airline fares, select window seats, and save e-ticket PDF.',
            'category': categories['travel-planning'],
            'status': 'COMPLETED',
            'priority': 'HIGH',
            'due_date': today - timedelta(days=5),
            'estimated_hours': 2.0,
            'tags': 'flight,booking,tokyo',
            'updated_offset_days': 4,
        },
        {
            'title': 'Purchase comprehensive travel & medical insurance',
            'description': 'Activate international health, flight delay, and baggage coverage policy.',
            'category': categories['budget-insurance'],
            'status': 'COMPLETED',
            'priority': 'URGENT',
            'due_date': today - timedelta(days=3),
            'estimated_hours': 1.5,
            'tags': 'insurance,safety',
            'updated_offset_days': 2,
        },
        {
            'title': 'Reserve JR Rail Pass & Narita Express seats',
            'description': 'Order 7-day regional rail voucher and reserve airport express transfer.',
            'category': categories['travel-planning'],
            'status': 'COMPLETED',
            'priority': 'MEDIUM',
            'due_date': today - timedelta(days=2),
            'estimated_hours': 1.0,
            'tags': 'rail,transit',
            'updated_offset_days': 1,
        },
        {
            'title': 'Organize passport, e-visa PDFs & offline maps',
            'description': 'Back up encrypted passport scans and download offline Tokyo/Kyoto maps.',
            'category': categories['packing-gear'],
            'status': 'COMPLETED',
            'priority': 'HIGH',
            'due_date': today - timedelta(days=1),
            'estimated_hours': 1.5,
            'tags': 'documents,passport',
            'updated_offset_days': 0,
        },
        # In Progress tasks
        {
            'title': 'Confirm Shibuya boutique hotel check-in & late arrival',
            'description': 'Message front desk with flight arrival time and verify breakfast voucher.',
            'category': categories['hotel-stays'],
            'status': 'IN_PROGRESS',
            'priority': 'URGENT',
            'due_date': today,
            'estimated_hours': 1.0,
            'tags': 'hotel,shibuya,checkin',
        },
        {
            'title': 'Finalize 7-day Kyoto & Osaka sightseeing itinerary',
            'description': 'Map temple opening hours, morning transit routes, and Fushimi Inari timing.',
            'category': categories['activities-tours'],
            'status': 'IN_PROGRESS',
            'priority': 'HIGH',
            'due_date': today + timedelta(days=1),
            'estimated_hours': 3.0,
            'tags': 'itinerary,kyoto,osaka',
        },
        {
            'title': 'Test universal GaN travel charger & camera batteries',
            'description': 'Verify Type-A/Type-C plug compatibility and charge spare mirrorless batteries.',
            'category': categories['packing-gear'],
            'status': 'IN_PROGRESS',
            'priority': 'MEDIUM',
            'due_date': today + timedelta(days=2),
            'estimated_hours': 1.0,
            'tags': 'gear,electronics',
        },
        {
            'title': 'Set international travel card spending limits & alerts',
            'description': 'Enable zero-FX travel card notifications and notify bank of travel dates.',
            'category': categories['budget-insurance'],
            'status': 'IN_PROGRESS',
            'priority': 'HIGH',
            'due_date': today - timedelta(days=1),
            'estimated_hours': 0.5,
            'tags': 'finance,card',
        },
        # To Do tasks
        {
            'title': 'Book teamLab Planets & museum skip-the-line tickets',
            'description': 'Reserve morning entry slots before tickets sell out for the weekend.',
            'category': categories['activities-tours'],
            'status': 'TODO',
            'priority': 'URGENT',
            'due_date': today + timedelta(days=1),
            'estimated_hours': 1.0,
            'tags': 'tickets,museum',
        },
        {
            'title': 'Renew international driving permit before departure',
            'description': 'Submit application form and passport photos at local licensing desk.',
            'category': categories['travel-planning'],
            'status': 'TODO',
            'priority': 'HIGH',
            'due_date': today - timedelta(days=2),
            'estimated_hours': 2.0,
            'tags': 'permit,urgent',
        },
        {
            'title': 'Pack weatherproof jacket, power bank & first-aid kit',
            'description': 'Keep lithium battery pack inside carry-on luggage per airline rules.',
            'category': categories['packing-gear'],
            'status': 'TODO',
            'priority': 'MEDIUM',
            'due_date': today + timedelta(days=4),
            'estimated_hours': 2.5,
            'tags': 'packing,carry-on',
        },
        {
            'title': 'Reserve traditional kaiseki dinner in Gion district',
            'description': 'Request counter seating for 7:30 PM and note dietary preferences.',
            'category': categories['activities-tours'],
            'status': 'TODO',
            'priority': 'LOW',
            'due_date': today + timedelta(days=6),
            'estimated_hours': 0.5,
            'tags': 'dining,kyoto',
        },
    ]

    created_count = 0
    for item in tasks_spec:
        offset_days = item.pop('updated_offset_days', None)
        task, created = Task.objects.get_or_create(
            title=item['title'],
            defaults={**item, 'assigned_to': demo_user},
        )
        if created:
            created_count += 1
            if offset_days is not None:
                Task.objects.filter(pk=task.pk).update(
                    updated_at=now - timedelta(days=offset_days)
                )

    # 4. Notifications
    notifications_spec = [
        {
            'title': 'Due Today: Hotel Check-In Confirmation',
            'message': '"Confirm Shibuya boutique hotel check-in & late arrival" is due today.',
            'notification_type': 'DEADLINE_WARNING',
            'is_read': False,
        },
        {
            'title': 'Overdue Task Reminder',
            'message': '"Renew international driving permit before departure" passed its due date.',
            'notification_type': 'OVERDUE_ALERT',
            'is_read': False,
        },
        {
            'title': '24-Hour Deadline Alert',
            'message': '"Book teamLab Planets & museum skip-the-line tickets" is due tomorrow.',
            'notification_type': 'DEADLINE_WARNING',
            'is_read': False,
        },
        {
            'title': 'Task Completed',
            'message': '"Organize passport, e-visa PDFs & offline maps" was marked completed.',
            'notification_type': 'TASK_COMPLETED',
            'is_read': True,
        },
        {
            'title': 'Welcome to TaskFlow Demo Workspace',
            'message': 'Explore the Dashboard analytics, drag-and-drop Kanban board, filters, and CSV/PDF reports.',
            'notification_type': 'SYSTEM',
            'is_read': True,
        },
    ]

    for n_spec in notifications_spec:
        Notification.objects.get_or_create(
            title=n_spec['title'],
            defaults={**n_spec, 'recipient': demo_user},
        )

    log(
        f'Seeded TaskFlow demo workspace ({created_count} new tasks, '
        f'{Task.objects.count()} total tasks, {Category.objects.count()} categories).'
    )
    return created_count


class Command(BaseCommand):
    help = 'Seeds initial sample categories, tasks, notifications, and demo user for TaskFlow'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Reset existing tasks, categories, and notifications before seeding.',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE('Seeding demo data for TaskFlow...'))
        seed_demo_workspace(reset=options.get('reset', False), stdout=self.stdout)
        self.stdout.write(
            self.style.SUCCESS('Ready to login with: username: demo | password: demo123 (or admin / admin123)')
        )
