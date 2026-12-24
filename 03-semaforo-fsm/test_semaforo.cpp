#include "semaforo.hpp"
#include <cstdio>
#include <cstdlib>

static void verificar(bool ok, const char* nome) {
    std::printf("%s: %s\n", ok ? "ok" : "FALHOU", nome);
    if (!ok) std::exit(1);
}

int main() {
    Semaforo s;
    s.atualizar(14999);
    verificar(s.estado() == Estado::Verde, "mantem o verde sem pedido");
    s.atualizar(15000);
    verificar(s.estado() == Estado::Amarelo, "verde termina no tempo maximo");
    s.atualizar(17000);
    verificar(s.pedestreLiberado(), "vermelho libera o pedestre");
    s.atualizar(23000);
    verificar(s.estado() == Estado::Verde, "ciclo volta ao verde");

    Semaforo p;
    p.pedirTravessia();
    p.atualizar(4999);
    verificar(p.estado() == Estado::Verde, "pedido respeita o verde minimo");
    p.atualizar(5000);
    verificar(p.estado() == Estado::Amarelo, "pedido antecipa o amarelo");

    Semaforo o(0xFFFFFFFFu - 999u);
    o.atualizar(13999);
    verificar(o.estado() == Estado::Verde, "estouro do contador: ainda verde");
    o.atualizar(14000);
    verificar(o.estado() == Estado::Amarelo, "estouro do contador: muda na hora certa");
}
