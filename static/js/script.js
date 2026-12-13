/**
 * MahaTravel – Explore Maharashtra
 * Frontend Interactive Scripts
 */

document.addEventListener('DOMContentLoaded', function () {
    // -------------------------------------------------------------
    // Auto-dismiss Flash Alerts
    // -------------------------------------------------------------
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            if (bsAlert) {
                bsAlert.close();
            }
        }, 6000);
    });

    // -------------------------------------------------------------
    // Enforce Min Date on Travel Date Inputs
    // -------------------------------------------------------------
    const dateInputs = document.querySelectorAll('input[type="date"]');
    const today = new Date().toISOString().split('T')[0];
    dateInputs.forEach(function (input) {
        if (!input.getAttribute('min')) {
            input.setAttribute('min', today);
        }
    });

    // -------------------------------------------------------------
    // Dynamic Booking Form Logic
    // -------------------------------------------------------------
    const destSelect = document.getElementById('booking_destination');
    const pkgSelect = document.getElementById('booking_package');
    const travellersInput = document.getElementById('number_of_travellers');
    
    const summaryDestName = document.getElementById('summary_dest_name');
    const summaryPkgName = document.getElementById('summary_pkg_name');
    const summaryPkgDuration = document.getElementById('summary_pkg_duration');
    const summaryTravellers = document.getElementById('summary_travellers');
    const summaryPerPerson = document.getElementById('summary_per_person');
    const summaryBasePrice = document.getElementById('summary_base_price');
    const summaryTax = document.getElementById('summary_tax');
    const summaryGrandTotal = document.getElementById('summary_grand_total');

    function formatINR(amount) {
        return '₹' + Math.round(amount).toLocaleString('en-IN');
    }

    function updateBookingSummary() {
        if (!pkgSelect || !travellersInput) return;

        const selectedOption = pkgSelect.options[pkgSelect.selectedIndex];
        const travellers = parseInt(travellersInput.value) || 1;

        if (summaryTravellers) summaryTravellers.textContent = travellers;

        if (destSelect && destSelect.selectedIndex > 0 && summaryDestName) {
            summaryDestName.textContent = destSelect.options[destSelect.selectedIndex].text;
        }

        if (selectedOption && selectedOption.value) {
            const price = parseFloat(selectedOption.getAttribute('data-price')) || 0;
            const duration = selectedOption.getAttribute('data-duration') || 'Standard Duration';
            const name = selectedOption.text.split('(')[0].trim();

            if (summaryPkgName) summaryPkgName.textContent = name;
            if (summaryPkgDuration) summaryPkgDuration.textContent = duration;
            if (summaryPerPerson) summaryPerPerson.textContent = formatINR(price);

            const baseTotal = price * travellers;
            const tax = Math.round(baseTotal * 0.05);
            const grandTotal = baseTotal + tax;

            if (summaryBasePrice) summaryBasePrice.textContent = formatINR(baseTotal);
            if (summaryTax) summaryTax.textContent = formatINR(tax);
            if (summaryGrandTotal) summaryGrandTotal.textContent = formatINR(grandTotal);
        } else {
            if (summaryPkgName) summaryPkgName.textContent = 'Please choose a package';
            if (summaryPkgDuration) summaryPkgDuration.textContent = '--';
            if (summaryPerPerson) summaryPerPerson.textContent = '₹0';
            if (summaryBasePrice) summaryBasePrice.textContent = '₹0';
            if (summaryTax) summaryTax.textContent = '₹0';
            if (summaryGrandTotal) summaryGrandTotal.textContent = '₹0';
        }
    }

    if (destSelect && pkgSelect) {
        destSelect.addEventListener('change', function () {
            const destId = this.value;
            if (!destId) {
                pkgSelect.innerHTML = '<option value="">-- Choose Destination First --</option>';
                updateBookingSummary();
                return;
            }

            pkgSelect.innerHTML = '<option value="">Loading packages...</option>';

            fetch('/api/packages/' + destId)
                .then(response => response.json())
                .then(data => {
                    pkgSelect.innerHTML = '<option value="">-- Select Tour Package --</option>';
                    if (data.packages && data.packages.length > 0) {
                        data.packages.forEach((pkg, index) => {
                            const opt = document.createElement('option');
                            opt.value = pkg.id;
                            opt.setAttribute('data-price', pkg.price);
                            opt.setAttribute('data-duration', pkg.duration);
                            opt.setAttribute('data-inclusions', pkg.inclusions);
                            opt.textContent = `${pkg.name} (${pkg.duration}) – ₹${pkg.price.toLocaleString('en-IN')}`;
                            if (index === 0) {
                                opt.selected = true;
                            }
                            pkgSelect.appendChild(opt);
                        });
                    } else {
                        pkgSelect.innerHTML = '<option value="">No packages available for this destination</option>';
                    }
                    updateBookingSummary();
                })
                .catch(err => {
                    console.error('Error fetching packages:', err);
                    pkgSelect.innerHTML = '<option value="">Failed to load packages</option>';
                });
        });

        pkgSelect.addEventListener('change', updateBookingSummary);
    }

    if (travellersInput) {
        travellersInput.addEventListener('input', updateBookingSummary);
        travellersInput.addEventListener('change', updateBookingSummary);
    }

    // Initial update if fields are pre-selected
    if (pkgSelect && pkgSelect.value) {
        updateBookingSummary();
    }

    // -------------------------------------------------------------
    // Budget Filter Range Label
    // -------------------------------------------------------------
    const budgetRange = document.getElementById('budget_range');
    const budgetDisplay = document.getElementById('budget_display');
    if (budgetRange && budgetDisplay) {
        budgetRange.addEventListener('input', function () {
            budgetDisplay.textContent = 'Up to ₹' + parseInt(this.value).toLocaleString('en-IN');
        });
    }

    // -------------------------------------------------------------
    // Print Voucher Button
    // -------------------------------------------------------------
    const printBtn = document.getElementById('print_voucher_btn');
    if (printBtn) {
        printBtn.addEventListener('click', function () {
            window.print();
        });
    }

    // -------------------------------------------------------------
    // Image Fallback Handling
    // -------------------------------------------------------------
    document.querySelectorAll('img').forEach(function (img) {
        img.addEventListener('error', function () {
            if (!this.getAttribute('data-tried-fallback')) {
                this.setAttribute('data-tried-fallback', 'true');
                this.src = '/static/images/default.jpg';
            }
        });
    });
});
