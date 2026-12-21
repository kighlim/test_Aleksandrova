"""Представления приложения bboard (главы 2, 9, 10, 12, 14, 15 учебника)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView

from .forms import BbForm, RubricFormSet
from .models import Bb, Rubric

PER_PAGE = 3


def index(request):
    """Главная страница: все объявления с пагинатором (глава 12)."""
    bbs = Bb.objects.select_related("rubric").all()
    rubrics = Rubric.objects.all()
    paginator = Paginator(bbs, PER_PAGE)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    context = {
        "page_obj": page_obj,
        "page": page_obj,
        "bbs": page_obj.object_list,
        "rubrics": rubrics,
    }
    return render(request, "bboard/index.html", context)


class BbRubricBbsView(ListView):
    """Объявления одной рубрики (главы 2, 10; ListView с paginate_by)."""

    template_name = "bboard/rubric_bbs.html"
    context_object_name = "bbs"
    paginate_by = PER_PAGE

    def get_queryset(self):
        return Bb.objects.select_related("rubric").filter(
            rubric_id=self.kwargs["rubric_id"]
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["rubrics"] = Rubric.objects.all()
        context["current_rubric"] = Rubric.objects.get(pk=self.kwargs["rubric_id"])
        return context


class BbDetailView(DetailView):
    """Подробная информация об объявлении (глава 10)."""

    model = Bb
    template_name = "bboard/bb_detail.html"
    context_object_name = "bb"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["rubrics"] = Rubric.objects.all()
        return context


class BbCreateView(LoginRequiredMixin, CreateView):
    """Добавление объявления (главы 9, 10, 13, 15)."""

    form_class = BbForm
    template_name = "bboard/bb_create.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["rubrics"] = Rubric.objects.all()
        return context

    def get_success_url(self):
        return reverse_lazy("detail", kwargs={"pk": self.object.pk})


@login_required
def rubrics(request):
    """Массовое редактирование рубрик через modelformset (глава 14)."""
    if request.method == "POST":
        formset = RubricFormSet(request.POST)
        if formset.is_valid():
            formset.save()
            messages.success(request, "Рубрики сохранены")
            return redirect("rubrics")
    else:
        formset = RubricFormSet(queryset=Rubric.objects.all())
    return render(request, "bboard/rubrics.html", {"formset": formset})
