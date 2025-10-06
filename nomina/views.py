from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.db import models 
from .models import Empleado, Nomina
from .forms import EmpleadoForm, NominaForm, NominaDetalleForm
from django.contrib.auth.decorators import login_required
from .decorators import login_required_message

def singup(request):    
    return render(request, 'nomina/signup.html',{'form': UserCreationForm})

# Vistas para Empleados
@login_required_message
def empleado_list(request):
    empleados = Empleado.objects.all()
    paginator = Paginator(empleados, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'nomina/empleado_list.html', {'page_obj': page_obj})

@login_required_message
def empleado_create(request):
    if request.method == 'POST':
        form = EmpleadoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Empleado creado exitosamente.')
            return redirect('empleado_list')
    else:
        form = EmpleadoForm()
    return render(request, 'nomina/empleado_form.html', {'form': form})

@login_required_message  
def empleado_update(request, pk):
    empleado = get_object_or_404(Empleado, pk=pk)
    if request.method == 'POST':
        form = EmpleadoForm(request.POST, instance=empleado)
        if form.is_valid():
            form.save()
            messages.success(request, 'Empleado actualizado exitosamente.')
            return redirect('empleado_list')
    else:
        form = EmpleadoForm(instance=empleado)
    return render(request, 'nomina/empleado_form.html', {'form': form})

@login_required_message
def empleado_delete(request, pk):
    empleado = get_object_or_404(Empleado, pk=pk)
    if request.method == 'POST':
        empleado.delete()
        messages.success(request, 'Empleado eliminado exitosamente.')
        return redirect('empleado_list')
    return render(request, 'nomina/empleado_confirm_delete.html', {'empleado': empleado})

# Vistas para Nóminas
@login_required_message
def nomina_list(request):
    nominas = Nomina.objects.all().order_by('-aniomes')
    paginator = Paginator(nominas, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'nomina/nomina_list.html', {'page_obj': page_obj})

@login_required_message
def nomina_create(request):
    if request.method == 'POST':
        form = NominaForm(request.POST)
        if form.is_valid():
            nomina = form.save()
            messages.success(request, 'Nómina creada exitosamente.')
            return redirect('nomina_detail', pk=nomina.pk)
    else:
        form = NominaForm()
    return render(request, 'nomina/nomina_form.html', {'form': form})

@login_required_message
def nomina_detail(request, pk):
    nomina = get_object_or_404(Nomina, pk=pk)
    detalles = nomina.nominadetalle_set.all()
    
    if request.method == 'POST':
        form = NominaDetalleForm(request.POST)
        if form.is_valid():
            detalle = form.save(commit=False)
            detalle.nomina = nomina
            detalle.save()
            messages.success(request, 'Detalle agregado exitosamente.')
            return redirect('nomina_detail', pk=nomina.pk)
    else:
        form = NominaDetalleForm()
    
    return render(request, 'nomina/nomina_detail.html', {
        'nomina': nomina,
        'detalles': detalles,
        'form': form
    })

@login_required_message
def nomina_delete(request, pk):
    nomina = get_object_or_404(Nomina, pk=pk)
    if request.method == 'POST':
        nomina.delete()
        messages.success(request, 'Nómina eliminada exitosamente.')
        return redirect('nomina_list')
    return render(request, 'nomina/nomina_confirm_delete.html', {'nomina': nomina})

def home(request):
    # Obtener estadísticas
    total_empleados = Empleado.objects.count()
    ultima_nomina = Nomina.objects.order_by('-aniomes').first()
    
    # Calcular promedio de sueldos
    if total_empleados > 0:
        promedio_sueldos = Empleado.objects.aggregate(
            avg_sueldo=models.Avg('sueldo')
        )['avg_sueldo']
    else:
        promedio_sueldos = 0
    
    context = {
        'total_empleados': total_empleados,
        'ultima_nomina': ultima_nomina,
        'promedio_sueldos': promedio_sueldos,
    }
    return render(request, 'nomina/home.html', context)