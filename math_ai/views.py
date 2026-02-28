from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from .ai_service import get_ai_response
from .models import ChatHistory

@login_required
def index(request):
    return render(request, 'index.html')

@login_required
def solve(request):
    if request.method == 'POST':
        problem = request.POST.get('problem', '')
        lang = request.POST.get('lang', 'uz')
        category = request.POST.get('category', 'math')
        
        image_file = request.FILES.get('image')
        audio_file = request.FILES.get('audio')
        
        image_data = None
        if image_file:
            image_data = image_file.read()
            
        audio_data = None
        if audio_file:
            audio_data = audio_file.read()
            
        if problem or image_data or audio_data:
            solution = get_ai_response(problem, category, lang, image_data, audio_data)
            
            # Save to history if successful and has problem text
            if solution and (not "Xatolik" in solution) and problem:
                ChatHistory.objects.create(
                    user=request.user,
                    category=category,
                    problem_text=problem,
                    solution_text=solution
                )
                
            return JsonResponse({'solution': solution})
        return JsonResponse({'error': 'Hech qanday ma\'lumot kiritilmadi!'}, status=400)
    return JsonResponse({'error': 'Noto\'g\'ri so\'rov!'}, status=405)

@login_required
def get_history(request):
    category = request.GET.get('category', 'math')
    history = ChatHistory.objects.filter(user=request.user, category=category).values(
        'id', 'problem_text', 'solution_text', 'timestamp'
    )[:20]
    return JsonResponse({'history': list(history)})

@login_required
def delete_history_item(request, item_id):
    try:
        ChatHistory.objects.get(id=item_id, user=request.user).delete()
        return JsonResponse({'status': 'ok'})
    except ChatHistory.DoesNotExist:
        return JsonResponse({'error': 'Topilmadi'}, status=404)

def register_view(request):
# ... rest of the file ...
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('math_ai:index')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('math_ai:index')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('math_ai:login')

from .models import Subscription
import json
@login_required
def subscribe(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        plan_type = data.get('plan_type')
        duration = data.get('duration')
        
        # In a real app, you would verify payment here (Visa card info)
        # For this demo, we auto-approve
        
        sub, created = Subscription.objects.update_or_create(
            user=request.user,
            defaults={
                'plan_type': plan_type,
                'duration': duration,
                'is_active': True
            }
        )
        return JsonResponse({'status': 'success', 'message': 'Obuna muvaffaqiyatli yakunlandi!'})
    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)
