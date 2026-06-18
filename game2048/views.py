from django.shortcuts import render, redirect


def home(request):
    if request.user.is_authenticated:
        return redirect('game:play')
    return render(request, 'home.html')


def privacy_view(request):
    sections = [
        {
            'title': '1. Data We Collect',
            'body':  'We collect your username, email address, gameplay statistics (scores, tiles, moves), IP address for fraud prevention, and payment details only when you request a withdrawal.'
        },
        {
            'title': '2. How We Use Your Data',
            'body':  'Your data is used solely to operate the platform: running the game, processing withdrawals, preventing fraud and cheating, sending reward notifications, and improving the service.'
        },
        {
            'title': '3. Data Sharing',
            'body':  'We do not sell, trade, or rent your personal data. Payment processors receive only the minimum information required to process your withdrawal request.'
        },
        {
            'title': '4. Cookies & Storage',
            'body':  'We use essential session cookies to keep you signed in and remember your preferences (theme, sound settings). We do not use advertising or third-party tracking cookies.'
        },
        {
            'title': '5. Data Retention',
            'body':  'Your account data is retained for as long as your account is active. You may request full deletion by contacting support@2048pro.com. Withdrawal records are kept for 7 years for legal compliance.'
        },
        {
            'title': '6. Security',
            'body':  'All passwords are hashed using Django\'s PBKDF2 algorithm. All connections are encrypted via HTTPS/TLS. We implement rate limiting, anti-fraud middleware, and server-side score validation.'
        },
        {
            'title': '7. Your Rights',
            'body':  'You have the right to access, correct, export, or delete your personal data at any time. To exercise these rights, email support@2048pro.com. We will respond within 72 hours.'
        },
        {
            'title': '8. Contact',
            'body':  'Questions or concerns about this policy? Email us at support@2048pro.com.'
        },
    ]
    return render(request, 'privacy.html', {'sections': sections})


def terms_view(request):
    sections = [
        {
            'title': '1. Acceptance',
            'body':  'By creating an account or using 2048 Pro, you agree to these Terms. If you do not agree, please do not use the service.'
        },
        {
            'title': '2. Eligibility',
            'body':  'You must be at least 18 years old to participate in the Play & Earn program and submit withdrawal requests.'
        },
        {
            'title': '3. Earnings & Withdrawals',
            'body':  'Coins earned through legitimate gameplay can be converted to Naira and withdrawn. Withdrawal requests are reviewed by our team within 1–3 business days. We reserve the right to refuse payouts to accounts exhibiting suspicious or fraudulent activity.'
        },
        {
            'title': '4. Fair Play',
            'body':  'Cheating, hacking, automated bot play, score manipulation, or exploiting bugs is strictly prohibited and will result in permanent account termination without refund of any accumulated coins.'
        },
        {
            'title': '5. Account Suspension',
            'body':  'We reserve the right to suspend or permanently ban any account that violates these Terms, engages in fraud, creates multiple accounts to abuse referral or daily reward systems, or harms other users.'
        },
        {
            'title': '6. Service Availability',
            'body':  'We strive for 99% uptime but do not guarantee uninterrupted access. We are not liable for any losses resulting from service downtime, data loss, or technical errors.'
        },
        {
            'title': '7. Changes',
            'body':  'We may update these Terms at any time. Continued use of the platform after changes are posted constitutes your acceptance of the revised Terms.'
        },
        {
            'title': '8. Contact',
            'body':  'For any questions regarding these Terms, contact us at support@2048pro.com.'
        },
    ]
    return render(request, 'terms.html', {'sections': sections})


def handler404(request, exception):
    return render(request, '404.html', status=404)


def handler500(request):
    return render(request, '500.html', status=500)
