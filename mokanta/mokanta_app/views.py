from django.shortcuts import render, HttpResponse

# Create your views here.
def home(request):
    return HttpResponse("hello")

def mokanta_page(request):
    return render(request=request, template_name="player.html")

def player_view(request):
    return render(request, 'player.html')

def song_list(request):
    # create code to count and list all songs with numbers
    # number should be 6 digit with leading 0
    # numbering should be sorted by date created, name
    return render(request, 'song_list.html')