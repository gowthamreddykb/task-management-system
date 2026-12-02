import json
from django.test import TestCase, Client
from django.contrib.auth.models import User
from categories.models import Category
from notifications.models import Notification
from tasks.models import Task
from tasks.management.commands.seed_data import seed_demo_workspace


class DeploymentAndDemoTests(TestCase):
    def setUp(self):
        self.client = Client()
        seed_demo_workspace(reset=True)

    def test_health_endpoint(self):
        resp = self.client.get('/health/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json(), {'status': 'ok', 'service': 'TaskFlow'})

    def test_login_page_displays_demo_access(self):
        resp = self.client.get('/login/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'demo / demo123')

    def test_unauthenticated_root_redirects_to_login(self):
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/login/', resp['Location'])

    def test_demo_login_and_dashboard_renders_seeded_data(self):
        resp = self.client.post('/login/', {'username': 'demo', 'password': 'demo123'})
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp['Location'], '/')

        dash = self.client.get('/')
        self.assertEqual(dash.status_code, 200)
        self.assertContains(dash, 'Book round-trip Tokyo flight tickets')
        self.assertContains(dash, 'Confirm Shibuya boutique hotel check-in')
        self.assertEqual(dash.context['total_tasks'], 12)
        self.assertEqual(dash.context['completed_tasks'], 4)
        self.assertEqual(dash.context['overdue_tasks'], 2)

    def test_api_stats_and_crud_and_reset_demo(self):
        stats = self.client.get('/api/tasks/stats/')
        self.assertEqual(stats.status_code, 200)
        data = stats.json()
        self.assertEqual(data['total'], 12)
        self.assertEqual(data['completed'], 4)
        self.assertEqual(data['overdue'], 2)

        # Create a task via API
        cat = Category.objects.first()
        create_resp = self.client.post(
            '/api/tasks/',
            data=json.dumps({
                'title': 'Verify live deployment task',
                'description': 'End-to-end CRUD check',
                'category': cat.id,
                'priority': 'HIGH',
                'status': 'TODO',
            }),
            content_type='application/json',
        )
        self.assertEqual(create_resp.status_code, 201)
        task_id = create_resp.json()['id']

        # Update status via PATCH
        patch_resp = self.client.patch(
            f'/api/tasks/{task_id}/status/',
            data=json.dumps({'status': 'COMPLETED'}),
            content_type='application/json',
        )
        self.assertEqual(patch_resp.status_code, 200)
        self.assertEqual(patch_resp.json()['status'], 'COMPLETED')

        # Reset demo workspace
        reset_resp = self.client.post('/api/tasks/reset_demo/')
        self.assertEqual(reset_resp.status_code, 200)
        self.assertEqual(Task.objects.count(), 12)
        self.assertEqual(Category.objects.count(), 5)
        self.assertEqual(Notification.objects.count(), 5)
        self.assertTrue(User.objects.filter(username='demo').exists())

    def test_render_https_csrf_login_and_stale_csrf_redirect(self):
        import re
        csrf_client = Client(enforce_csrf_checks=True)
        get_resp = csrf_client.get(
            '/login/',
            HTTP_HOST='task-management-system-kj0x.onrender.com',
            HTTP_X_FORWARDED_PROTO='https',
        )
        self.assertEqual(get_resp.status_code, 200)
        self.assertIn('csrftoken', get_resp.cookies)
        match = re.search(rb'name="csrfmiddlewaretoken" value="([^"]+)"', get_resp.content)
        self.assertIsNotNone(match)
        token = match.group(1).decode()

        post_resp = csrf_client.post(
            '/login/',
            {'username': 'demo', 'password': 'demo123', 'csrfmiddlewaretoken': token},
            HTTP_HOST='task-management-system-kj0x.onrender.com',
            HTTP_ORIGIN='https://task-management-system-kj0x.onrender.com',
            HTTP_REFERER='https://task-management-system-kj0x.onrender.com/login/',
            HTTP_X_FORWARDED_PROTO='https',
        )
        self.assertEqual(post_resp.status_code, 302)
        self.assertEqual(post_resp['Location'], '/')

        # Stale/missing CSRF on /login/ redirects cleanly instead of raw 403
        stale_resp = csrf_client.post(
            '/login/',
            {'username': 'demo', 'password': 'demo123'},
            HTTP_HOST='task-management-system-kj0x.onrender.com',
            HTTP_ORIGIN='https://task-management-system-kj0x.onrender.com',
            HTTP_REFERER='https://task-management-system-kj0x.onrender.com/login/',
            HTTP_X_FORWARDED_PROTO='https',
        )
        self.assertEqual(stale_resp.status_code, 302)
        self.assertIn('/login/', stale_resp['Location'])
