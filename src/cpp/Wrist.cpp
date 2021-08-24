#include "Wrist.h"

Wrist::Wrist() {
    curl_id = ID_WRIST;
    forwards = FORWARDS_WRIST;
    back = BACK_WRIST;
}

Wrist::Wrist(SCServo& servos) {

    this->servos = servos;

    curl_id = ID_WRIST;
    forwards = FORWARDS_WRIST;
    back = BACK_WRIST;

    servos.writeByte(curl_id, P_LIMIT_TEMPERATURE, 25);

}

int Wrist::curl(float percentage, int time){ // 1 = fully extended, 0 = fully curled
    int servoPosition;
    if (back < forwards){
        servoPosition = (((back - forwards) * percentage) + forwards);
    }else {
        servoPosition = (forwards - ((forwards - back) * percentage));
    }
    return servos.WritePos(curl_id,  servoPosition,  time);
}

int Wrist::get_temp() {
    return servos.ReadTemper(curl_id);
}

int Wrist::get_load() {
    return servos.ReadLoad(curl_id);
}

float Wrist::get_pos() {
    float percentage;
    float servoPosition = servos.ReadPos(curl_id);
    if (back < forwards){
        percentage = (servoPosition - forwards)/(back - forwards);
    } else {
        percentage = (forwards - servoPosition)/(forwards - back);
    }
    return percentage;
}