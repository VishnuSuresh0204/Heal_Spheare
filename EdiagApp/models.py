from django.db import models

# Create your models here.
class Login(models.Model):
    email = models.EmailField(max_length=100, null=True)
    password = models.CharField(max_length=100, null=True)
    userType = models.CharField(max_length=100, null=True)
    is_active = models.IntegerField(default=1) # 1 for active, 0 for inactive

class UserReg(models.Model):
    user = models.ForeignKey(Login,on_delete=models.CASCADE,null = True)
    first_name = models.CharField(max_length = 20)
    last_name = models.CharField(max_length = 20)
    contact = models.CharField(max_length = 20)
    email = models.EmailField()
    address = models.CharField(max_length = 50)
    password = models.CharField(max_length=100, null=True)
    health = models.CharField(max_length = 500,null= True)
    status = models.CharField(max_length=50, null=True, default='pending')
    image = models.FileField(null=True)
    gender = models.CharField(max_length=20, null=True)



class Doctor(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    address = models.TextField()
    image = models.FileField(null=True, upload_to="profile")
    loginId = models.ForeignKey(Login, on_delete=models.CASCADE, null=True) 
    medical_license_number = models.CharField(max_length=255,null=True)
    specialization=models.CharField(max_length=255,default="")

class Pharmacist(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    address = models.TextField()
    image = models.FileField(null=True, upload_to="profile")
    loginId = models.ForeignKey(Login, on_delete=models.CASCADE, null=True) 
    pharmacy_license_number = models.CharField(max_length=255,null=True)
    pharmacy_name = models.CharField(max_length=255,null=True)

class Medicine(models.Model):
    pid=models.ForeignKey(Pharmacist, on_delete=models.CASCADE, null=True)
    name=models.CharField(max_length=255)
    price=models.IntegerField()
    desc=models.CharField(max_length=255,null=True, blank=True)
    qty=models.IntegerField()
    image = models.FileField(null=True, upload_to="profile")
    date=models.DateField(null=True)
    expiry=models.DateField(null=True)
    side_effects=models.CharField(max_length=255,null=True)
    orginal_Price=models.IntegerField(null=True)

class DoctorAppointments(models.Model):
    date=models.DateField()
    time=models.TimeField()
    desc=models.CharField(max_length=255,null=True, blank=True)
    status=models.CharField(max_length=255,null=True, blank=True)
    did=models.ForeignKey(Doctor, on_delete=models.CASCADE, null=True)
    uid=models.ForeignKey(UserReg, on_delete=models.CASCADE, null=True)    

class Prescription(models.Model):
    uid=models.ForeignKey(UserReg, on_delete=models.CASCADE, null=True)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    pharmacist = models.ForeignKey(Pharmacist, on_delete=models.CASCADE)
    appointment = models.ForeignKey(DoctorAppointments, on_delete=models.CASCADE, null=True, blank=True)
    date = models.DateTimeField(auto_now_add=True)
    medicines = models.CharField(max_length=100,null=True) 
    instructions = models.CharField(max_length=100,null=True) 
    status = models.CharField(max_length=100, default='Pending')

class MedicineOrder(models.Model):
    Pharmacist = models.ForeignKey(Pharmacist, on_delete=models.CASCADE, null=True)
    uid = models.ForeignKey(UserReg, on_delete=models.CASCADE, null=True)
    mid = models.ForeignKey(Medicine, on_delete=models.CASCADE, null=True)
    date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=50, default='in_cart')
    qty = models.IntegerField(null=True)
    total = models.IntegerField(null=True)
    profit = models.IntegerField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if self.mid and self.qty:
            self.profit = (int(self.mid.price) - int(self.mid.orginal_Price)) * int(self.qty)
        super(MedicineOrder, self).save(*args, **kwargs)

class Feedback(models.Model):
    user = models.ForeignKey(UserReg, on_delete=models.CASCADE)
    feedback_text = models.TextField()
    rating = models.IntegerField(null=True, blank=True)
    date_submitted = models.DateTimeField(auto_now_add=True)
