// =============================================================
//  Chaveiro 3D - PH SOUND Som e Acessórios
//  Formato: alto-falante (subwoofer) visto de frente
//  Impressão FDM, face plana na mesa, sem suportes.
//  Parte: "all" (peça única), "corpo", "letras", "ph", "parafusos"
//         ou "detalhes" (letras + ph + parafusos juntos)
// =============================================================
parte = "all";

D        = 62;     // diâmetro do alto-falante (mm)
R        = D/2;
zb       = 2.4;    // topo da base
zf       = 3.6;    // topo do anel externo (carcaça)
relevo   = 0.8;    // altura do texto em relevo
anel_in  = R - 6.6; // raio interno do anel com texto
fonte    = "Liberation Sans:style=Bold";
txt_top  = "PH SOUND";
txt_bot  = "SOM E ACESSÓRIOS";
furo     = 2.6;    // raio do furo da argola (5,2 mm)
engrossar = 0.2;   // engrossa as letras (mm por lado): traço mínimo > linha do bico 0,4
$fn = 128;

// ---------- utilitários ----------
// largura relativa de cada letra (espaçamento proporcional)
function lw(c) = c == " " ? 0.45 : c == "I" ? 0.38 : c == "M" ? 1.05 :
                 (c == "O" || c == "Ó" || c == "D" || c == "C") ? 0.9 : 0.8;
function soma(s, n) = n <= 0 ? 0 : soma(s, n - 1) + lw(s[n - 1]);

module arc_text(s, r, size, passo, em_cima=true) {
    n = len(s);
    k = passo / r * 180 / PI;                    // graus por unidade de largura
    total = soma(s, n) * k;
    for (i = [0 : n - 1]) {
        pos = (soma(s, i) + lw(s[i]) / 2) * k;   // centro da letra i
        a = em_cima ? 90 + total/2 - pos : 270 - total/2 + pos;
        rotate([0, 0, em_cima ? a - 90 : a + 90])
            translate([0, em_cima ? r : -r])
                offset(r = engrossar) text(s[i], size = size, font = fonte, halign = "center", valign = "center");
    }
}

// ---------- corpo ----------
module base() {
    linear_extrude(zb) {
        circle(r = R);
        hull() {                       // orelha da argola
            translate([0, R - 2]) circle(r = 6);
            translate([0, R + 4]) circle(r = 5.5);
        }
    }
}
module furo_argola() {
    translate([0, R + 4, -1]) cylinder(r = furo, h = 20);
}
module carcaca() {                     // anel externo
    difference() {
        cylinder(r = R, h = zf);
        translate([0, 0, -1]) cylinder(r = anel_in, h = 10);
    }
}
module parafusos() {                   // 4 cabeças de parafuso (peça separada, só acima do anel)
    intersection() {
        for (a = [25, 155, 205, 335])
            rotate([0, 0, a]) translate([R - 3.3, 0, zf])
                difference() {
                    scale([1, 1, 0.45]) sphere(r = 1.5, $fn = 32);
                    translate([0, 0, 0.3]) cube([2.2, 0.5, 2], center = true);   // fenda
                }
        translate([0, 0, zf]) cylinder(r = R + 1, h = 5);
    }
}
module suspensao() {                   // borda de borracha (surround)
    rotate_extrude() translate([anel_in - 2.3, zb]) circle(r = 2.3, $fn = 48);
    cylinder(r = anel_in, h = zb);
}
module cone() {                        // cone côncavo com sulcos concêntricos
    r1 = anel_in - 4.2;
    difference() {
        rotate_extrude() polygon([[0, 0], [r1, 0], [r1, 3.4], [8.6, 2.6], [0, 2.6]]);
        for (rr = [11.5, 15]) {
            zz = 2.6 + (rr - 8.6) / (r1 - 8.6) * 0.8;
            translate([0, 0, zz - 0.35])
                difference() { cylinder(r = rr + 0.3, h = 2); cylinder(r = rr - 0.3, h = 2); }
        }
    }
}
module calota() {                      // calota central (dust cap)
    cylinder(r = 8.6, h = 2.6);
    translate([0, 0, 2.6]) cylinder(r1 = 8.6, r2 = 7.6, h = 2.2);
}
module corpo() {
    difference() {
        union() { base(); carcaca(); suspensao(); cone(); calota(); }
        furo_argola();
    }
}

// ---------- detalhes em relevo (peças separadas para pintar) ----------
module letras() {
    r_txt = (R + anel_in) / 2;
    translate([0, 0, zf]) linear_extrude(relevo) {
        arc_text(txt_top, r_txt, 4.2, 5.2, true);
        arc_text(txt_bot, r_txt, 3.3, 4.1, false);
    }
}
module ph() {
    translate([0, 0, 4.8]) linear_extrude(relevo)
        offset(r = engrossar) text("PH", size = 6.2, font = fonte, halign = "center", valign = "center");
}

module detalhes() { letras(); ph(); parafusos(); }

if      (parte == "corpo")     corpo();
else if (parte == "letras")    letras();
else if (parte == "ph")        ph();
else if (parte == "parafusos") parafusos();
else if (parte == "detalhes")  detalhes();
else { color("#1b1b1b") corpo(); color("#e3262e") letras(); color("#e3262e") ph(); color("#c9ccd2") parafusos(); }
