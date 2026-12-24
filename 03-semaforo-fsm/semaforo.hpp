// Semáforo com botão de pedestre. Sem delay() e sem dependência de hardware:
// a mesma classe pode ser usada em um microcontrolador, passando millis().
#pragma once
#include <stdint.h>

enum class Estado { Verde, Amarelo, Vermelho };

class Semaforo {
public:
    static constexpr uint32_t VERDE_MIN = 5000;
    static constexpr uint32_t VERDE_MAX = 15000;
    static constexpr uint32_t AMARELO = 2000;
    static constexpr uint32_t VERMELHO = 6000;

    explicit Semaforo(uint32_t agora = 0) : inicio_(agora) {}

    void pedirTravessia() {
        if (estado_ != Estado::Vermelho) pedido_ = true;
    }

    void atualizar(uint32_t agora) {
        // Subtração sem sinal: continua correta quando o contador estoura.
        const uint32_t decorrido = agora - inicio_;
        switch (estado_) {
        case Estado::Verde:
            if (decorrido >= VERDE_MAX || (pedido_ && decorrido >= VERDE_MIN))
                mudar(Estado::Amarelo, agora);
            break;
        case Estado::Amarelo:
            if (decorrido >= AMARELO) {
                pedido_ = false;
                mudar(Estado::Vermelho, agora);
            }
            break;
        case Estado::Vermelho:
            if (decorrido >= VERMELHO) mudar(Estado::Verde, agora);
            break;
        }
    }

    Estado estado() const { return estado_; }
    bool pedestreLiberado() const { return estado_ == Estado::Vermelho; }

private:
    void mudar(Estado novo, uint32_t agora) {
        estado_ = novo;
        inicio_ = agora;
    }
    Estado estado_ = Estado::Verde;
    uint32_t inicio_;
    bool pedido_ = false;
};
