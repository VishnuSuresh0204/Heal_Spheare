from django.shortcuts import render, redirect, get_object_or_404
from .models import *
from django.contrib.auth import authenticate
from django.contrib.auth.hashers import make_password, check_password
from django.contrib import messages
from django.db.models import Q
from datetime import date, datetime
import os

# Create your views here.

def Index(request):
    return render(request,'index.html')

def ad(request):
    Login.objects.create(email="admin@gmail.com",password="admin123",userType="Admin")
    return redirect("/")


def login(request):
    if request.method == 'POST':
        email = request.POST.get("email")
        password = request.POST.get("password")

        user = Login.objects.filter(email=email).first()

        if user is None:
            messages.error(request, "Invalid email or password.")
            return redirect('/login/')

        if user.userType == "Admin":
            messages.success(request, "Logged in as Admin")
            return redirect('/admin_home/')


        elif user.userType == "User":
            user_profile = UserReg.objects.filter(user=user,status="userApprove").first()
            if user_profile:
                request.session['uid'] = user_profile.id  # Store UserReg ID
                messages.success(request, "Login Successful")
                return redirect('/user_home/')
            else:
                messages.error(request, "User profile not found.")
                return redirect('/login/')

        elif user.userType == "Doctor":
            doctor = Doctor.objects.filter(loginId=user).first()
            if doctor:
                if user.is_active: # Assuming is_active is used for approval
                     request.session['uid'] = doctor.id
                     messages.success(request, "Login Successful as Doctor")
                     return redirect('/doctorHome/')
                else:
                    messages.error(request, "Doctor profile not approved.")
                    return redirect('/login/')
            else:
                messages.error(request, "Doctor profile not found.")
                return redirect('/login/')

        elif user.userType == "Pharmacist":
            pharmacist = Pharmacist.objects.filter(loginId=user).first()
            if pharmacist:
                if user.is_active:
                    request.session['uid'] = pharmacist.id
                    messages.success(request, "Login Successful as Pharmacist")
                    return redirect('/pharmaHome/')
                else:
                    messages.error(request, "Pharmacist profile not approved.")
                    return redirect('/login/')
            else:
                messages.error(request, "Pharmacist profile not found.")
                return redirect('/login/')

        else:
            messages.error(request, "Invalid user type.")
            return redirect('/login/')

    return render(request, 'login.html')

def client_reg(request):
    if request.method == 'POST':
        first_name = request.POST["fname"]
        last_name = request.POST["lname"]
        contact = request.POST["phone"]
        email = request.POST["email"]
        address = request.POST["address"]
        password = request.POST["password"]
        health = request.POST.get("health", "")

        image = request.FILES.get("image")

        if Login.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect('/client_reg')

        user = Login.objects.create(email=email, password=password, userType="User")
        UserReg.objects.create(
            user=user,
            first_name=first_name,
            last_name=last_name,
            contact=contact,
            email=email,
            address=address,
            health=health,
            password=password,
            image=image,
            gender=request.POST.get("gender"),
            status="userApprove"
        )

        messages.success(request, "User Registered Successfully!")
        return redirect("/login")

    return render(request, 'client_reg.html')




# def staff_reg(request):
#     if request.method == 'POST':
#         name = request.POST["fname"]
#         location = request.POST["loc"]
#         contact = request.POST["phone"]
#         email = request.POST["email"]
#         password = request.POST["password"]
#         address = request.POST["address"]

#         if Login.objects.filter(email=email).exists():
#             messages.error(request, "Email already registered.")
#             return redirect('/lab_reg')

#         user = Login.objects.create(email=email, password=password, userType="Staff")
#         Collection_Staff.objects.create(
#             user=user,
#             name=name,
#             location=location,
#             contact=contact,
#             email=email,password=password,
#             address=address
#         )

#         messages.success(request, "Lab Registered Successfully!")
#         return redirect("/login")

#     return render(request, 'staff_reg.html')

def admin_home(request):
    return render(request,'admin_home.html')

def admin_client(request):
    data = UserReg.objects.all()
    return render(request,'admin_client.html',{"data":data})


def admin_action(request):
    id = request.GET.get("id")
    action = request.GET.get("action")
    if(action == "userBlock"):
        client = UserReg.objects.get(id = id)
        client.status = "userBlock"
        client.save()
        return redirect("/admin_client")
    elif(action == "userApprove"):
        client = UserReg.objects.get(id = id)
        client.status = "userApprove"
        client.save()
        return redirect("/admin_client")



def profile_user(request):
    userid = request.session.get("uid")
    if not userid:
        return redirect('/login/')
    data = UserReg.objects.get(id=userid)
    return render(request, 'user_profile.html', {"data": data})

def update_user(request):
    userid = request.session.get("uid")
    if not userid:
        return redirect('/login/')
    user_reg = UserReg.objects.get(id=userid)

    if request.method == "POST":
        if request.POST.get("fname"):
            user_reg.first_name = request.POST.get("fname")
        if request.POST.get("lname"):
            user_reg.last_name = request.POST.get("lname")
        if request.POST.get("phone"):
            user_reg.contact = request.POST.get("phone")
        if request.POST.get("email"):
            user_reg.email = request.POST.get("email")
        if request.POST.get("address"):
            user_reg.address = request.POST.get("address")
        if request.POST.get("health"):
            user_reg.health = request.POST.get("health")
        if request.POST.get("gender"):
            user_reg.gender = request.POST.get("gender")
        
        if request.FILES.get("image"):
            user_reg.image = request.FILES.get("image")

        user_reg.save()
        messages.success(request, "Profile updated successfully!")
        return redirect("/profile_user/")

    return render(request, "user_update.html", {"data": user_reg})

def user_home(request):
    return render(request,'user_home.html')






# ============================================================
# PHARMACY VIEWS
# ============================================================

def doctor_register(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        password = request.POST.get("password")
        address = request.POST.get("address")
        medical_license_number = request.POST.get("medical_license_number")
        specialization = request.POST.get("specialization")
        image = request.FILES.get("image")
        if Login.objects.filter(email=email).exists():
            messages.error(request, "User already exists")
        elif Doctor.objects.filter(phone=phone).exists():
            messages.error(request, "This phone number is already registered")
        else:
            new_user = Login.objects.create(email=email, password=password, userType="Doctor", is_active=0)
            Doctor.objects.create(name=name, email=email, phone=phone, address=address,
                                  image=image, medical_license_number=medical_license_number,
                                  specialization=specialization, loginId=new_user)
            messages.success(request, "Doctor registration successful. Awaiting Admin approval.")
            return redirect("/login")
    return render(request, "doctor_reg.html")


def pharmacist_register(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        password = request.POST.get("password")
        address = request.POST.get("address")
        pharmacy_license_number = request.POST.get("pharmacy_license_number")
        pharmacy_name = request.POST.get("pharmacy_name")
        image = request.FILES.get("image")
        if Login.objects.filter(email=email).exists():
            messages.error(request, "User already exists")
        elif Pharmacist.objects.filter(phone=phone).exists():
            messages.error(request, "This phone number is already registered")
        else:
            new_user = Login.objects.create(email=email, password=password, userType="Pharmacist", is_active=0)
            Pharmacist.objects.create(name=name, email=email, phone=phone, address=address,
                                      image=image, loginId=new_user,
                                      pharmacy_license_number=pharmacy_license_number,
                                      pharmacy_name=pharmacy_name)
            messages.success(request, "Pharmacist registration successful. Awaiting Admin approval.")
            return redirect("/login")
    return render(request, "pharmacist_reg.html")


def pharmaHome(request):
    return render(request, "Pharmacist/index.html")


def doctorHome(request):
    return render(request, "doctor/index.html")


# --- Pharmacist views ---

def pharmaProfile(request):
    uid = request.session.get("uid")
    data = Pharmacist.objects.filter(id=uid)
    return render(request, "Pharmacist/pharmacist_Profile.html", {"data": data})


def update_pharmaProfile(request):
    uid = request.session.get("uid")
    data = Pharmacist.objects.get(id=uid)
    if request.method == "POST":
        data.name = request.POST.get("name")
        data.phone = request.POST.get("phone")
        data.address = request.POST.get("address")
        data.pharmacy_license_number = request.POST.get("pharmacy_license_number")
        data.pharmacy_name = request.POST.get("pharmacy_name")
        if request.FILES.get("image"):
            data.image = request.FILES.get("image")
        data.save()
        messages.success(request, "Profile updated successfully")
        return redirect("/pharmaProfile/")
    return render(request, "Pharmacist/update_pharmacist_Profile.html", {"data": [data]})


def addmedicine(request):
    uid = request.session.get("uid")
    ph = Pharmacist.objects.get(id=uid)
    if request.method == "POST":
        name = request.POST.get("name")
        price = request.POST.get("price")
        desc = request.POST.get("desc")
        qty = request.POST.get("qty")
        mdate = request.POST.get("date")
        expiry = request.POST.get("expiry")
        side_effects = request.POST.get("side_effects")
        orginal_Price = request.POST.get("orginal_Price")
        image = request.FILES.get("image")
        Medicine.objects.create(name=name, price=price, desc=desc, qty=qty, image=image,
                                date=mdate, expiry=expiry, side_effects=side_effects,
                                orginal_Price=orginal_Price, pid=ph)
        messages.success(request, "Medicine added successfully")
        return redirect("/view_medicine_pharma/")
    return render(request, "Pharmacist/addmedicine.html")


def view_medicine_pharma(request):
    uid = request.session.get("uid")
    ph = Pharmacist.objects.get(id=uid)
    data = Medicine.objects.filter(pid=ph)
    return render(request, "Pharmacist/view_medicine.html", {"data": data})


def update_medicine(request):
    mid = request.GET.get("id")
    data = Medicine.objects.filter(id=mid)
    if request.method == "POST":
        name = request.POST.get("name")
        price = request.POST.get("price")
        desc = request.POST.get("desc")
        qty = request.POST.get("qty")
        mdate = request.POST.get("date")
        expiry = request.POST.get("expiry")
        if mdate == "": mdate = None
        if expiry == "": expiry = None
        side_effects = request.POST.get("side_effects")
        orginal_Price = request.POST.get("orginal_Price")
        if request.FILES.get("image"):
            data.update(name=name, price=price, desc=desc, qty=qty, date=mdate,
                        expiry=expiry, side_effects=side_effects, orginal_Price=orginal_Price,
                        image=request.FILES.get("image"))
        else:
            data.update(name=name, price=price, desc=desc, qty=qty, date=mdate,
                        expiry=expiry, side_effects=side_effects, orginal_Price=orginal_Price)
        messages.success(request, "Updated successfully")
        return redirect("/view_medicine_pharma/")
    return render(request, "Pharmacist/update_medicine.html", {"data": data})


def delete_med(request):
    mid = request.GET.get("id")
    Medicine.objects.filter(id=mid).delete()
    messages.success(request, "Medicine Deleted")
    return redirect("/view_medicine_pharma/")


def sales_Medicine(request):
    return render(request, "Pharmacist/sales_Medicine.html")


def pharmacist_view_orders(request):
    uid = request.session.get("uid")
    ph = Pharmacist.objects.get(id=uid)
    orders = MedicineOrder.objects.filter(Pharmacist=ph, status="Placed")
    if request.method == "POST":
        oid = request.POST.get("order_id")
        MedicineOrder.objects.filter(id=oid).update(status="Confirmed")
        messages.success(request, "Order Confirmed!")
        return redirect("/pharmacist_view_orders/")
    return render(request, "Pharmacist/view_orders.html", {"orders": orders})


# --- Doctor views ---

def doctorProfile(request):
    uid = request.session.get("uid")
    data = Doctor.objects.filter(id=uid)
    return render(request, "doctor/DoctorProfile.html", {"data": data})


def update_doctorProfile(request):
    uid = request.session.get("uid")
    data = Doctor.objects.get(id=uid)
    if request.method == "POST":
        data.name = request.POST.get("name")
        data.phone = request.POST.get("phone")
        data.address = request.POST.get("address")
        data.medical_license_number = request.POST.get("medical_license_number")
        data.specialization = request.POST.get("specialization")
        if request.FILES.get("image"):
            data.image = request.FILES.get("image")
        data.save()
        messages.success(request, "Profile updated successfully")
        return redirect("/doctorProfile/")
    return render(request, "doctor/update_DoctorProfile.html", {"data": [data]})


def doc_view_bookings(request):
    uid = request.session.get("uid")
    dr = Doctor.objects.get(id=uid)
    view = DoctorAppointments.objects.filter(did=dr)
    # Build a set of user IDs that already have a prescription from this doctor
    prescribed_uids = set(
        Prescription.objects.filter(doctor=dr).values_list("uid_id", flat=True)
    )
    # Map uid_id -> prescription_id for direct link building in template
    uid_to_presc_id = {
        p.uid_id: p.id
        for p in Prescription.objects.filter(doctor=dr)
    }
    return render(request, "doctor/doc_view_bookings.html", {
        "view": view,
        "prescribed_uids": prescribed_uids,
        "uid_to_presc_id": uid_to_presc_id,
    })


def doc_view_prescription(request):
    uid = request.session.get("uid")
    dr = Doctor.objects.get(id=uid)
    appointment_id = request.GET.get("aid")
    
    # Get the exact prescription linked to this appointment (since our new fix)
    presc = Prescription.objects.filter(doctor=dr, appointment_id=appointment_id).first()
    
    # Fallback to the classic lookup for older database entries created before the foreign key was added
    if not presc:
        presc = Prescription.objects.filter(
            doctor=dr, 
            uid=DoctorAppointments.objects.get(id=appointment_id).uid
        ).last()

    if not presc:
        messages.error(request, "No prescription found for this appointment.")
        return redirect("/doc_view_bookings/")
        
    return render(request, "Doctor/doc_view_prescription.html", {"i": presc})


def accept_doc_booking(request):
    bid = request.GET.get("bid")
    DoctorAppointments.objects.filter(id=bid).update(status="Accepted")
    messages.success(request, "Booking Approved")
    return redirect("/doc_view_bookings/")


def decline_doc_booking(request):
    bid = request.GET.get("bid")
    DoctorAppointments.objects.filter(id=bid).update(status="Decline")
    messages.success(request, "Booking Declined")
    return redirect("/doc_view_bookings/")


def prescription_patient(request):
    aid = request.GET.get("id")
    appt = DoctorAppointments.objects.get(id=aid)
    ph = Pharmacist.objects.all()
    if request.method == "POST":
        ph_id = request.POST.get("pharmacist")
        meds = request.POST.get("medicines")
        instr = request.POST.get("instructions")
        Prescription.objects.create(
            uid=appt.uid, doctor=appt.did, pharmacist_id=ph_id, 
            medicines=meds, instructions=instr, appointment=appt
        )
        appt.status = "Prescribed"
        appt.save()
        messages.success(request, "Prescription created")
        return redirect("/doc_view_bookings/")
    return render(request, "doctor/prescription_patient.html", {"pharmacists": ph, "appointment": appt})


# --- User pharmacy views ---

def view_medicine(request):
    data = Medicine.objects.all()
    return render(request, "User/user_viewMedicine.html", {"data": data})


def view_medicineDetails(request):
    mid = request.GET.get("id")
    data = Medicine.objects.filter(id=mid)
    return render(request, "User/user_viewMedicineDetails.html", {"data": data})


def _get_user_or_redirect(request, doc=False, ph=False):
    """Helper: return (UserReg/Doctor/Pharmacist, None) or (None, redirect_response) if session invalid."""
    uid = request.session.get("uid")
    if not uid:
        role = "Doctor" if doc else ("Pharmacist" if ph else "User")
        messages.error(request, f"Please login as a {role} to access this page.")
        return None, redirect("/login/")
    
    try:
        if doc:
            return Doctor.objects.get(id=uid), None
        elif ph:
            return Pharmacist.objects.get(id=uid), None
        else:
            return UserReg.objects.get(id=uid), None
    except (UserReg.DoesNotExist, Doctor.DoesNotExist, Pharmacist.DoesNotExist):
        messages.error(request, "Account not found. Please login again.")
        return None, redirect("/login/")


def add_to_cart(request):
    user, redir = _get_user_or_redirect(request)
    if redir:
        return redir
    mid = request.GET.get("id")
    try:
        med = Medicine.objects.get(id=mid)
    except Medicine.DoesNotExist:
        messages.error(request, "Medicine not found.")
        return redirect("/view_medicine/")
    MedicineOrder.objects.create(uid=user, mid=med, Pharmacist=med.pid, qty=1, total=med.price, status="in_cart")
    messages.success(request, "Successfully Added to Cart")
    return redirect("/view_medicine/")


def place_order(request):
    user, redir = _get_user_or_redirect(request)
    if redir:
        return redir
    orders = MedicineOrder.objects.filter(uid=user, status="in_cart")
    if request.method == "POST":
        if not orders.exists():
            messages.error(request, "Your cart is empty.")
            return redirect("/view_medicine/")
        for order in orders:
            order.status = "Placed"
            order.save()
            if order.mid.qty > 0:
                order.mid.qty -= 1
                order.mid.save()
        messages.success(request, "Order Placed Successfully! Waiting for Pharmacist Confirmation.")
        return redirect("/user_home/")
    return render(request, "User/place_order.html", {"orders": orders})


def remove_from_cart(request):
    user, redir = _get_user_or_redirect(request)
    if redir:
        return redir
    oid = request.GET.get("id")
    MedicineOrder.objects.filter(id=oid, uid=user).delete()
    messages.success(request, "Item removed from cart.")
    return redirect("/place_order/")


def add_feedback(request):
    user, redir = _get_user_or_redirect(request)
    if redir:
        return redir
    if request.method == "POST":
        text = request.POST.get("feedback_text")
        rating = request.POST.get("rating")
        Feedback.objects.create(user=user, feedback_text=text, rating=rating)
        messages.success(request, "Feedback submitted! Thank you.")
        return redirect("/user_home/")
    return render(request, "User/add_feedback.html")


def user_view_doctors(request):
    data = Doctor.objects.filter(loginId__is_active=1)
    return render(request, "User/view_doctors.html", {"data": data})


def user_book_doctor(request):
    user, redir = _get_user_or_redirect(request)
    if redir:
        return redir
    did = request.GET.get("did")
    dr = get_object_or_404(Doctor, id=did)
    if request.method == "POST":
        appt_date = request.POST.get("date")
        appt_time = request.POST.get("time")
        desc = request.POST.get("desc")
        DoctorAppointments.objects.create(uid=user, did=dr, date=appt_date,
                                          time=appt_time, desc=desc, status="Booked")
        messages.success(request, "Appointment Booked Successfully!")
        return redirect("/user_view_appointments/")
    return render(request, "User/book_appointment.html", {"dr": dr})


def user_view_appointments(request):
    user, redir = _get_user_or_redirect(request)
    if redir:
        return redir
    data = DoctorAppointments.objects.filter(uid=user).order_by("-id")
    return render(request, "User/view_bookedappointment.html", {"data": data})


def user_view_prescriptions(request):
    user, redir = _get_user_or_redirect(request)
    if redir:
        return redir
    data = Prescription.objects.filter(uid=user).order_by("-id")
    return render(request, "User/view_prescription.html", {"data": data})


def user_view_prescription_detail(request, id):
    prescription = get_object_or_404(Prescription, id=id)
    return render(request, "User/view_prescription_detail.html", {"i": prescription})


def user_view_bought_history(request):
    user, redir = _get_user_or_redirect(request)
    if redir:
        return redir
    orders = MedicineOrder.objects.filter(uid=user, status="Paid").order_by("-id")
    return render(request, "User/bought_history.html", {"orders": orders})


def user_invoice(request):
    user, redir = _get_user_or_redirect(request)
    if redir:
        return redir
    data = MedicineOrder.objects.filter(uid=user, status="Paid").order_by("-id")
    return render(request, "User/Invoice_details.html", {"invoice": data})


def chat(request):
    return redirect("/user_home/")


# --- Admin pharmacy management ---

def admin_view_doctors(request):
    data = Doctor.objects.all()
    return render(request, "Admin/admin_view_doctors.html", {"data": data})


def admin_view_phar(request):
    data = Pharmacist.objects.all()
    return render(request, "Admin/admin_view_phar.html", {"data": data})


def approve_doctor(request):
    did = request.GET.get("did")
    Login.objects.filter(id=did).update(is_active=1)
    return redirect("/admin_view_doctors/")


def reject_doctor(request):
    did = request.GET.get("did")
    Doctor.objects.filter(loginId_id=did).delete()
    Login.objects.filter(id=did).delete()
    return redirect("/admin_view_doctors/")


def accept_pharma(request):
    did = request.GET.get("did")
    Login.objects.filter(id=did).update(is_active=1)
    return redirect("/admin_view_phar/")


def reject_pharma(request):
    did = request.GET.get("did")
    Pharmacist.objects.filter(loginId_id=did).delete()
    Login.objects.filter(id=did).delete()
    return redirect("/admin_view_phar/")


def dr_viewMedicine(request):
    query = request.GET.get("q", "")
    if query:
        data = Medicine.objects.filter(name__icontains=query)
    else:
        data = Medicine.objects.all()
    return render(request, "Doctor/dr_viewMedicine.html", {"data": data, "query": query})


def dr_viewMedicinedetails(request):
    mid = request.GET.get("id")
    data = Medicine.objects.filter(id=mid)
    return render(request, "Doctor/dr_viewMedicinedetails.html", {"data": data})

def invoice_detail(request, id):
    order = get_object_or_404(MedicineOrder, id=id)
    return render(request, "User/invoice_detail_view.html", {"order": order})

def user_view_confirmed_orders(request):
    user, redir = _get_user_or_redirect(request)
    if redir:
        return redir
    orders = MedicineOrder.objects.filter(uid=user, status="Confirmed")
    return render(request, "User/confirmed_orders.html", {"orders": orders})

def payment_medicine(request):
    oid = request.GET.get("oid")
    order = get_object_or_404(MedicineOrder, id=oid)
    if request.method == "POST":
        order.status = "Paid"
        order.save()
        messages.success(request, "Payment Successful! Your order is being processed.")
        return redirect("/user_home/")
    return render(request, "User/payment_medicine.html", {"order": order})


def pharmacist_view_prescriptions(request):
    user, redir = _get_user_or_redirect(request, ph=True)
    if redir:
        return redir
    data = Prescription.objects.filter(pharmacist=user).order_by("-id")
    return render(request, "Pharmacist/view_prescriptions.html", {"data": data})

def pharmacist_fulfill_presc(request):
    pid = request.GET.get("id")
    Prescription.objects.filter(id=pid).update(status="Fulfilled")
    messages.success(request, "Prescription marked as Fulfilled.")
    return redirect("/pharmacist_view_prescriptions/")
