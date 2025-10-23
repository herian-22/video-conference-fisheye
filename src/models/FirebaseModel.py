import firebase_admin
from firebase_admin import credentials, initialize_app, firestore

app = None


def ensure_db():
    """Inisialisasi Firebase Admin hanya sekali, kembalikan db client."""
    try:
        app = firebase_admin.get_app()
    except ValueError:
        _PRIVATE_TOKEN = {
            "type": "service_account",
            "project_id": "moil-parameters",
            "private_key_id": "d046c9d2c814fadc39518a01a6136bbfdfb8b69f",
            "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQDlS7lXrqoiGeYr\n4HIy9vUpoe14dndVk3+4WIxx+5bHE60+bgQcA7SyVb3XX6KklGPn5lxLz2tOX4FF\n+1K5+qUeQv11SlwY4g0SiPgbm+hH0Z3OTP12Ww1WFRTeQdiGFEn8nq9/xwna+YF1\nykNUS/Fw1k25cFRprC6LQqAE8f8LvYADcTmcbN78nrB7s/DaOrWF1XwjDyEbrg0d\np7Mr4PSbSZQsxAhSNqe3nVeszNJU997DFolqJZDACjxpU8TCdjzwu+Ie/DKBLgpM\noYfdGEqepk8v4rrB/p4DdHKMzl6CXy5d2Viq9+Y5b6ZffHrFkr0H/Fs4npHneRb4\nsm8oVwW9AgMBAAECggEAGA0UlJYpWdjaHBWXnPFq/1IxGL7iXwtQ7Qr6tlUDuH9/\nn0oGa9LWsBMOzenF41n+TbuLyFbqJEcfxfGp+ICKM82mjNg/J0wEv4I29hxpJale\n0l4ggvrjf/lHnlWNSukTZqhVc8NyrPGZavvLiqrJmUKdVftqm0f4fNqA8uvYSwiD\ncoffILbxGPZTr6ecXJKaaX1VomvVpf+q/e6rwUGnmxf705k1dE3BuOOmDg2Y+qKQ\nI+K5S9iLUDUc9447pQjrX1Wt208TVQNdxlQVI9hnKm6jXK0s3Egrv/6uQIYU5PBX\n79e9EbhIAAbeihlI68PgOW17Wx0uJH+Y4sqV0uI5WQKBgQDymqZe4Jkm2gdflWtA\nZdPFzztsxVr/dPNom86ph+bWdeqtRli+NLUi9dZT4DW4aNPvDO9r2/P1BWLhCJhE\n3lVr3prOXQ0ec1qKPOjetGRE0Jp2yXVC4MxmCwhIOtCM+7R9akflxeW0jS+NHO3j\nGzwOA4OLAjnC8p2kvWVg8q1HRQKBgQDx9PQXoL3ISEzBUdxIIy6Z+3zGbjFn2Kzh\n8z+GkPW4HdhFfzvfBUhQ+l55RqF4tZKAlCXl+xc6E0nnqADOTNiLuDz7VAo4qtfR\nl5IGZwOfqReq4W5tBDESgnmxaWAW9cYmvsq8t1hr2XvW0wKFamxIk40gcYL5EZkP\nZlL2kCfQGQKBgQCLX1EI3JrfeQ4XWW2+F0GsODt5Z3+5lmRnymrVdh+lQSTK2skM\nrJcLOJQip4H1KTPn91RscHYcYzXE9f0UQ25rg/0HZOmufrKbDBb0KkoYRocWivH0\ns9R5IwllBXTeKZQtIKuhUyl9qkaRGPeJKxI7MsWVTHgGiP8Lr0rYgVIOyQKBgBIf\npA0FCFIxQDaW2CY7JGl6Uf1XEbJSo5iFLPP6db1l1uZVwnlRHvqZ1mvFI6E0EJY7\nAp+4cCP0f+uvROgvD2Vf1omI4P8fpOzZKqH6I2ZZNyGgozHdR4O4bD8iwoTVwhLy\n5aK/JQtnDgSoZ57wus2w57hPaF0ZuVpS8tHvOFw5AoGACDpc7rd1zpFIAhzryAhW\n1UaI+9bjgi1i+/W+KmrsX3HC0zEDhv54px7suheU+fbQYM0N+8eFeq7L2f59XZbw\nAjz1SSw8niO81NxGxbOI6tz6T1RvxNV/jiwdjruVHlAgdasaZC8PYNBAWn0NB/Cs\nRpDQmaCeAdBDEIi1LrA8z3w=\n-----END PRIVATE KEY-----\n",
            "client_email": "firebase-adminsdk-qhgxg@moil-parameters.iam.gserviceaccount.com",
            "client_id": "117948852740737504260",
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/firebase-adminsdk-qhgxg%40moil-parameters.iam.gserviceaccount.com",
            "universe_domain": "googleapis.com"
        }
        cred = credentials.Certificate(_PRIVATE_TOKEN)
        app = initialize_app(cred)
    return firestore.client(app)
