from django.shortcuts import render, HttpResponse

# Create your views here.
def home(request):
    return HttpResponse("hello")

def mokanta_page(request):
    return render(request=request, template_name="player.html")

def player_view(request):
    return render(request, 'player.html')
