// =============================================================
//  Chaveiro 3D (360°) - PH SOUND Som e Acessórios
//  Miniatura de alto-falante automotivo completo:
//  ímã (T-yoke + ferrite + placa superior), carcaça com janelas,
//  aranha, flange com parafusos, suspensão, cone, calota e terminais.
//  Impressão FDM: em pé sobre o ímã (traseira na mesa), frente para cima.
//  parte = "all" | "corpo" | "letras" | "ph" | "parafusos" | "terminal"
//          | "detalhes" (todas as peças de cor juntas)
// =============================================================
parte = "all";

fonte   = "Liberation Sans:style=Bold";
txt_top = "PH SOUND";
txt_bot = "SOM E ACESSÓRIOS";
engrossar = 0.2;   // engrossa as letras (mm por lado): traço mínimo > linha do bico 0,4
$fn = 120;

// ---------- dimensões (mm) ----------
R_fl   = 31;     // raio externo da flange (Ø62)
z_fl0  = 22;     // base da flange
z_fl1  = 24.2;   // topo da flange
r_sur  = 24.6;   // raio interno da flange = borda da suspensão
// ímã
z_bp = 1.6;  r_bp = 13;    // placa traseira (T-yoke)
z_mg = 6.6;  r_mg = 16;    // ferrite
z_tp = 8.2;  r_tp = 14;    // placa superior
// carcaça (cesta)
r_b0 = 14;   r_b1 = 30.5;  // raio embaixo (z_tp) e em cima (z_fl0)
function r_cesta(z) = r_b0 + (r_b1 - r_b0) * (z - z_tp) / (z_fl0 - z_tp);
esp    = 1.4;    // profundidade das janelas
n_bra  = 6;      // braços da cesta
furo   = 2.6;    // furo da argola (Ø5,2)

// ---------- utilitários ----------
function lw(c) = c == " " ? 0.45 : c == "I" ? 0.38 : c == "M" ? 1.05 :
                 (c == "O" || c == "Ó" || c == "D" || c == "C") ? 0.9 : 0.8;
function soma(s, n) = n <= 0 ? 0 : soma(s, n - 1) + lw(s[n - 1]);
module arc_text(s, r, size, passo, em_cima=true) {
    k = passo / r * 180 / PI;
    total = soma(s, len(s)) * k;
    for (i = [0 : len(s) - 1]) {
        pos = (soma(s, i) + lw(s[i]) / 2) * k;
        a = em_cima ? 90 + total/2 - pos : 270 - total/2 + pos;
        rotate([0, 0, em_cima ? a - 90 : a + 90])
            translate([0, em_cima ? r : -r])
                offset(r = engrossar) text(s[i], size = size, font = fonte, halign = "center", valign = "center");
    }
}
module frustum(z0, z1, off=0) {
    translate([0, 0, z0])
        cylinder(r1 = r_cesta(z0) + off, r2 = r_cesta(z1) + off, h = z1 - z0);
}
module setor(a0, a1, r=60) {
    polygon([[0,0], for (a = [a0 : (a1 - a0) / 12 : a1]) [r*cos(a), r*sin(a)]]);
}

// ---------- ímã ----------
module ima() {
    cylinder(r = r_bp, h = z_bp);
    translate([0,0,z_bp - 0.05]) {                // ferrite com bordas chanfradas (sobrepõe 0,05)
        cylinder(r1 = r_mg - 0.6, r2 = r_mg, h = 0.6);
        translate([0,0,0.6]) cylinder(r = r_mg, h = z_mg - z_bp - 1.2);
        translate([0,0,z_mg - z_bp - 0.6]) cylinder(r1 = r_mg, r2 = r_mg - 0.6, h = 0.6);
    }
    translate([0,0,z_mg - 0.05]) cylinder(r = r_tp, h = z_tp - z_mg + 0.05);
}

// ---------- carcaça com janelas e aranha ----------
module janelas() {
    za = z_tp + 1.3;  zb = z_fl0 - 1.2;
    for (k = [0 : n_bra - 1]) {
        a = 30 + k * 360 / n_bra;                 // braços em 30°, 90°, ...
        intersection() {
            difference() { frustum(za, zb, 2); frustum(za - 1, zb + 1, -esp); }
            linear_extrude(40) setor(a + 9, a + 360/n_bra - 9);
        }
    }
}
module aranha() {                                 // ondulações visíveis pelas janelas
    for (z = [z_tp + 2.2, z_tp + 3.6, z_tp + 5.0])
        translate([0,0,z]) rotate([0,0,1.5]) rotate_extrude($fn = 120)
            translate([r_cesta(z) - esp, 0]) circle(r = 0.55, $fn = 16);
}
module cesta() {
    difference() { frustum(z_tp, z_fl0); janelas(); }
    intersection() { aranha(); frustum(z_tp, z_fl0); }
}

// ---------- flange, orelha e parafusos ----------
module flange() {
    translate([0,0,z_fl0]) cylinder(r = R_fl, h = z_fl1 - z_fl0);
    translate([0,0,z_fl0 - 0.8]) cylinder(r1 = r_cesta(z_fl0 - 0.8) - 0.3, r2 = R_fl, h = 0.8);
}
module orelha() {
    translate([0,0,z_fl0]) linear_extrude(z_fl1 - z_fl0) hull() {
        translate([0, R_fl - 3]) circle(r = 6);
        translate([0, R_fl + 4]) circle(r = 5.5);
    }
}
module parafusos() {                              // só a parte acima da flange
    intersection() {
        for (a = [25, 155, 205, 335]) rotate([0,0,a]) translate([R_fl - 3.2, 0, z_fl1])
            difference() {
                scale([1, 1, 0.45]) sphere(r = 1.5, $fn = 32);
                translate([0,0,0.3]) cube([2.2, 0.5, 2], center = true);
            }
        translate([0,0,z_fl1]) cylinder(r = R_fl + 1, h = 5);
    }
}

// ---------- frente: suspensão, cone e calota ----------
z_cone_in = 19.8;  r_cap = 8.6;
module suspensao() {
    rotate_extrude() translate([r_sur - 2.3, z_fl1]) circle(r = 2.3, $fn = 48);
}
module recesso_cone() {                           // volume removido = cone côncavo
    r1 = r_sur - 4.6;
    rotate_extrude() polygon([[0, z_cone_in], [r1, z_fl1], [r1, 40], [0, 40]]);
}
module sulcos_cone() {
    r1 = r_sur - 4.6;
    for (rr = [12, 15.5]) {
        zz = z_cone_in + (rr) / r1 * (z_fl1 - z_cone_in);
        translate([0,0,zz - 0.45])
            difference() { cylinder(r = rr + 0.3, h = 1); cylinder(r = rr - 0.3, h = 1); }
    }
}
module calota() {                                 // domo
    intersection() {
        translate([0,0,z_cone_in - 0.3]) cylinder(r = r_cap, h = 10.3);
        translate([0,0,z_cone_in + 4.6 - 12]) sphere(r = 12, $fn = 120);
    }
}
module ph_calota() {
    intersection() {
        translate([0,0,z_cone_in]) linear_extrude(10)
            offset(r = engrossar) text("PH", size = 5.6, font = fonte, halign = "center", valign = "center");
        translate([0,0,z_cone_in + 4.6 - 12]) sphere(r = 12.8, $fn = 120);
    }
}

// ---------- bloco de terminais (embaixo, sobre o ímã) ----------
module bloco_terminais() {
    translate([-5, -(r_mg + 1.2), z_mg]) cube([10, 4.5, 4.6]);
}
module terminal(x) { translate([x, -(r_mg - 0.6), z_mg + 4.6]) cylinder(r = 1.1, h = 1.8, $fn = 24); }

// ---------- traseira: ventilação e marca gravada ----------
module traseira_cortes() {
    translate([0,0,-1]) cylinder(r = 2.4, h = 6);                   // ventilação do polo
    translate([0,0,-0.01]) linear_extrude(0.6) mirror([1,0,0]) {
        arc_text("PH SOUND", 8.4, 3.0, 3.2, true);
    }
}

// ---------- montagem ----------
module corpo() {
    difference() {
        union() {
            ima(); cesta(); flange(); orelha();
            frustum(z_tp, z_fl0, -esp);                                   // miolo (traseira do cone)
            translate([0,0,z_fl0 - 0.5]) cylinder(r = r_sur, h = z_fl1 - z_fl0 + 0.5);
            suspensao();
            bloco_terminais(); terminal(-2.6);
        }
        recesso_cone();
        sulcos_cone();
        traseira_cortes();
        translate([0, R_fl + 4, 0]) cylinder(r = furo, h = 40);       // furo da argola
    }
    calota();
}
module letras() {
    translate([0,0,z_fl1]) linear_extrude(0.8) {
        r_txt = (R_fl + r_sur) / 2;
        arc_text(txt_top, r_txt, 4.2, 5.2, true);
        arc_text(txt_bot, r_txt, 3.3, 4.1, false);
    }
}
module ph() { difference() { ph_calota(); calota(); } }
module terminal_pos() { terminal(2.6); }                              // terminal +
module detalhes() { letras(); ph(); parafusos(); terminal_pos(); }

if      (parte == "corpo")     corpo();
else if (parte == "letras")    letras();
else if (parte == "ph")        ph();
else if (parte == "parafusos") parafusos();
else if (parte == "terminal")  terminal_pos();
else if (parte == "detalhes")  detalhes();
else { color("#1b1b1b") corpo(); color("#e3262e") letras(); color("#e3262e") ph();
       color("#c9ccd2") parafusos(); color("#e3262e") terminal_pos(); }
