
document.addEventListener("DOMContentLoaded", function () {
    const klienti = document.getElementById("id_klienti");
    const kontakti = document.getElementById("id_kontakti");

    if (!klienti || !kontakti) {
        return;
    }

    function perditesoKontaktin() {
        const klientiZgjedhur =
            klienti.options[klienti.selectedIndex];

        kontakti.value = klientiZgjedhur
            ? klientiZgjedhur.dataset.kontakti || ""
            : "";

        kontakti.placeholder = klienti.value
            ? "Nuk ka kontakt të regjistruar"
            : "Zgjidh fillimisht klientin";
    }

    klienti.addEventListener("change", perditesoKontaktin);

    perditesoKontaktin();
});
