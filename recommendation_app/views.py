import os
import json
import io
import cv2
import base64
import pytesseract
import matplotlib.pyplot as plt
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.contrib.auth import logout
from .services.azure_openai import get_credit_card_recommendation

# ==========================
# ✅ Page Views
# ==========================
def home_view(request):
    return render(request, 'home.html')

def about_view(request):
    return render(request, 'about.html')

def logout_view(request):
    return render(request, 'logout.html')

def cards_view(request):
    """ Handles storing and displaying credit cards in session. """
    credit_cards = request.session.get('credit_cards', [])

    if request.method == "POST":
        cards_input = request.POST.get("credit_cards", "")
        credit_cards = [card.strip() for card in cards_input.split(",") if card.strip()]
        request.session['credit_cards'] = credit_cards  # Save in session

    return render(request, "cards.html", {"credit_cards": credit_cards})


@csrf_exempt 
def get_recommendation(request):
    """ Fetches best credit card recommendation using Azure OpenAI. """
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            credit_cards = data.get('credit_cards', '').strip()
            category = data.get('category', '').strip()
            ecommerce_site = data.get('ecommerce_site', '').strip()

            print("credit_cards:", credit_cards)  # Debug log
            print("category:", category)  # Debug log
            print("ecommerce_site:", ecommerce_site)  # Debug log

            # Ensure all fields are filled out
            if not credit_cards or not category or not ecommerce_site:
                return JsonResponse({"error": "All fields are required"}, status=400)

            recommendation = get_credit_card_recommendation(credit_cards, category, ecommerce_site)
            return JsonResponse({"recommendation": recommendation})

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request method"}, status=405)


# ==========================
# ✅ Expense View (Upload & OCR Extraction)
# ==========================
def extract_amount_from_image(image_path):
    """ Extracts amount from uploaded payment screenshot using OCR. """
    try:
        image = cv2.imread(image_path)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        text = pytesseract.image_to_string(gray)

        # Extract numerical values that resemble amounts
        amounts = [float(word.replace(',', '')) for word in text.split() if word.replace(',', '').replace('.', '').isdigit()]
        return max(amounts) if amounts else None

    except Exception as e:
        print("Error extracting text:", e)
        return None

def expense_view(request):
    """ Handles expense tracking and chart generation. """
    if request.method == 'POST' and request.FILES.get('screenshot'):
        file = request.FILES['screenshot']
        file_name = default_storage.save(f'temp/{file.name}', ContentFile(file.read()))
        file_path = os.path.join(default_storage.location, file_name)

        amount = extract_amount_from_image(file_path)

        if amount is not None:
            # Ensure 'expenses' is a session list
            if 'expenses' not in request.session:
                request.session['expenses'] = []
            request.session['expenses'].append(amount)
            request.session.modified = True  # Mark session as modified

        return JsonResponse({'amount': amount, 'message': 'File uploaded successfully'})  # Updated response

    return render(request, 'expense.html')  # Render expense page for GET request

# ==========================
# ✅ User Logout
# ==========================
def user_logout(request):
    logout(request)
    return redirect('home')  # Redirect to home page after logout

# ==========================
# ✅ Generate Expense Chart
# ==========================
def generate_chart(request):
    """ Generates a spending chart based on session data. """
    expenses = request.session.get('expenses', [])
    categories = ["Food", "Shopping", "Bills", "Other"]  # Example categories
    category_totals = {cat: 0 for cat in categories}

    for i, amount in enumerate(expenses):
        category_totals[categories[i % len(categories)]] += amount  # Cycle categories

    fig, ax = plt.subplots()
    ax.bar(category_totals.keys(), category_totals.values(), color=['blue', 'green', 'red', 'purple'])
    ax.set_ylabel("Amount (₹)")
    ax.set_title("Spending by Category")

    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)
    chart_url = base64.b64encode(img.getvalue()).decode()
    plt.close()

    return JsonResponse({'chart_url': f'data:image/png;base64,{chart_url}'})
