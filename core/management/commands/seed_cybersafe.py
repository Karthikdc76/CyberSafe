from django.core.management.base import BaseCommand

from core.models import LearningModule, QuizQuestion
from core.seed_data import LEARNING_MODULES, QUIZ_QUESTIONS


class Command(BaseCommand):
    help = "Seed CyberSafe learning modules and quiz questions idempotently."

    def handle(self, *args, **options) -> None:
        modules_by_slug: dict[str, LearningModule] = {}

        for data in LEARNING_MODULES:
            slug = data["slug"]
            defaults = {k: v for k, v in data.items() if k != "slug"}
            module, created = LearningModule.objects.update_or_create(
                slug=slug,
                defaults=defaults,
            )
            modules_by_slug[slug] = module
            action = "Created" if created else "Updated"
            self.stdout.write(f"  {action} module: {module.title}")

        for item in QUIZ_QUESTIONS:
            module = modules_by_slug.get(item["module_slug"])
            question, created = QuizQuestion.objects.update_or_create(
                order=item["order"],
                defaults={
                    "module": module,
                    "topic_label": item["topic_label"],
                    "prompt": item["prompt"],
                    "options": item["options"],
                    "correct_index": item["correct_index"],
                    "explanation": item["explanation"],
                    "is_active": True,
                },
            )
            action = "Created" if created else "Updated"
            self.stdout.write(f"  {action} quiz question #{question.order}")

        self.stdout.write(
            self.style.SUCCESS(
                f"CyberSafe seed complete: {len(modules_by_slug)} modules, {len(QUIZ_QUESTIONS)} quiz questions."
            )
        )
