from django.shortcuts import render, redirect


def home(request):
    if request.user.is_authenticated:
        return redirect('game:play')
    return render(request, 'home.html')


def privacy_view(request):
    sections = [
        {'title': '1. Data We Collect', 'body': 'We collect your username, email, gameplay stats, IP address, and payment details for withdrawals.'},
        {'title': '2. How We Use Data', 'body': 'Data is used to operate the game, process withdrawals, prevent fraud, and send notifications.'},
        {'title': '3. Data Sharing', 'body': 'We do not sell your data. Payment processors only receive what is needed to process withdrawals.'},
        {'title': '4. Cookies', 'body': 'Essential session cookies only — no third-party tracking cookies.'},
        {'title': '5. Security', 'body': 'All passwords are hashed. Connections use HTTPS/TLS. Rate limiting and anti-fraud systems protect your account.'},
        {'title': '6. Your Rights', 'body': 'You may access, correct, or delete your data at any time. Email support@2048pro.com.'},
    ]
    return render(request, 'privacy.html', {'sections': sections})


def terms_view(request):
    return render(request, 'terms.html')


def handler404(request, exception):
    return render(request, '404.html', status=404)


def handler500(request):
    return render(request, '500.html', status=500)
