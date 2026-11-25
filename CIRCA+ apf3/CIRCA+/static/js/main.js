// Script principal de interactividad para CIRCA+

document.addEventListener('DOMContentLoaded', () => {
    // 1. Manejo dinámico de niveles y grados en el formulario de postulación
    const levelSelect = document.getElementById('level');
    const gradeSelect = document.getElementById('grade');

    const gradesByLevel = {
        'Inicial': [
            'Inicial 3 Años',
            'Inicial 4 Años',
            'Inicial 5 Años'
        ],
        'Primaria': [
            '1° de Primaria',
            '2° de Primaria',
            '3° de Primaria',
            '4° de Primaria',
            '5° de Primaria',
            '6° de Primaria'
        ],
        'Secundaria': [
            '1° de Secundaria',
            '2° de Secundaria',
            '3° de Secundaria',
            '4° de Secundaria',
            '5° de Secundaria'
        ]
    };

    if (levelSelect && gradeSelect) {
        function updateGrades() {
            const selectedLevel = levelSelect.value;
            const currentSelectedGrade = gradeSelect.getAttribute('data-selected') || '';
            gradeSelect.innerHTML = '<option value="">-- Seleccionar Grado --</option>';

            if (selectedLevel && gradesByLevel[selectedLevel]) {
                gradesByLevel[selectedLevel].forEach(grade => {
                    const opt = document.createElement('option');
                    opt.value = grade;
                    opt.textContent = grade;
                    if (grade === currentSelectedGrade) {
                        opt.selected = true;
                    }
                    gradeSelect.appendChild(opt);
                });
            }
        }

        levelSelect.addEventListener('change', updateGrades);
        if (levelSelect.value) {
            updateGrades();
        }
    }

    // 2. Restricción numérica para campos DNI (8 dígitos) y Teléfonos (9 dígitos)
    const dniInputs = document.querySelectorAll('input[name="student_dni"], input[name="parent_dni"]');
    dniInputs.forEach(input => {
        input.addEventListener('input', (e) => {
            e.target.value = e.target.value.replace(/\D/g, '').slice(0, 8);
        });
    });

    const phoneInputs = document.querySelectorAll('input[name="parent_phone"]');
    phoneInputs.forEach(input => {
        input.addEventListener('input', (e) => {
            e.target.value = e.target.value.replace(/\D/g, '').slice(0, 9);
        });
    });

    // 3. Copiar código de postulación al portapapeles
    const copyBtn = document.getElementById('btn-copy-code');
    if (copyBtn) {
        copyBtn.addEventListener('click', () => {
            const code = copyBtn.getAttribute('data-code');
            navigator.clipboard.writeText(code).then(() => {
                const originalText = copyBtn.innerHTML;
                copyBtn.innerHTML = '✓ ¡Copiado!';
                setTimeout(() => {
                    copyBtn.innerHTML = originalText;
                }, 2000);
            });
        });
    }

    // 4. Botón Imprimir Ficha Oficial
    const printBtn = document.getElementById('btn-print-ticket');
    if (printBtn) {
        printBtn.addEventListener('click', () => {
            window.print();
        });
    }

    // 5. Modal de actualización de estado de postulación para directores
    const updateModal = document.getElementById('update-status-modal');
    const modalForm = document.getElementById('modal-update-form');
    const modalAppCode = document.getElementById('modal-app-code');
    const modalStudent = document.getElementById('modal-student-name');
    const modalStatusSelect = document.getElementById('modal-status-select');
    const modalNotesInput = document.getElementById('modal-notes-input');

    document.querySelectorAll('.btn-open-status-modal').forEach(button => {
        button.addEventListener('click', () => {
            const id = button.getAttribute('data-id');
            const code = button.getAttribute('data-code');
            const student = button.getAttribute('data-student');
            const status = button.getAttribute('data-status');
            const notes = button.getAttribute('data-notes') || '';

            if (modalForm) {
                modalForm.action = `/dashboard/postulacion/${id}/actualizar`;
                modalAppCode.textContent = code;
                modalStudent.textContent = student;
                modalStatusSelect.value = status;
                modalNotesInput.value = notes;
                updateModal.style.display = 'flex';
            }
        });
    });

    const closeButtons = document.querySelectorAll('.close-modal');
    closeButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            if (updateModal) updateModal.style.display = 'none';
        });
    });

    window.addEventListener('click', (e) => {
        if (e.target === updateModal) {
            updateModal.style.display = 'none';
        }
    });

    // 6. Marcado rápido de asistencia masiva
    const markAllPresentBtn = document.getElementById('btn-mark-all-present');
    if (markAllPresentBtn) {
        markAllPresentBtn.addEventListener('click', () => {
            document.querySelectorAll('input[type="radio"][value="Presente"]').forEach(radio => {
                radio.checked = true;
            });
        });
    }
});
