#include "Finger.h"


Finger::Finger() {
    curl_id = -1;
    out = 450;
    in = 450;
    wiggle_id = -1;
    left = 450;
    right = 450;
}


Finger::Finger(SCServo& servos, Fingers_Enum finger_type) {
    this->servos = servos;
    switch (finger_type) {
        case Fingers_Enum::THUMB:
            curl_id = ID_THUMB_CURL;
            out = OUT_THUMB;
            in = IN_THUMB;
            wiggle_id = ID_THUMB_WIGGLE;
            left = LEFT_THUMB;
            right = RIGHT_THUMB;
            break;
        case Fingers_Enum::INDEX:
            curl_id = ID_INDEX_CURL;
            out = OUT_INDEX;
            in = IN_INDEX;
            wiggle_id = ID_INDEX_WIGGLE;
            left = LEFT_INDEX;
            right = RIGHT_INDEX;
            break;
        case Fingers_Enum::MIDDLE:
            curl_id = ID_MIDDLE_CURL;
            out = OUT_MIDDLE;
            in = IN_MIDDLE;
            wiggle_id = ID_MIDDLE_WIGGLE;
            left = LEFT_MIDDLE;
            right = RIGHT_MIDDLE;
            break;
        case Fingers_Enum::RING:
            curl_id = ID_RING_CURL;
            out = OUT_RING;
            in = IN_RING;
            wiggle_id = ID_RING_WIGGLE;
            left = LEFT_RING;
            right = RIGHT_RING;
            break;
        case Fingers_Enum::PINKY:
            curl_id = ID_PINKY_CURL;
            out = OUT_PINKY;
            in = IN_PINKY;
            wiggle_id = ID_PINKY_WIGGLE;
            left = LEFT_PINKY;
            right = RIGHT_PINKY;
            break;
        default:
            Finger();
            break;
    }
    servos.writeByte(curl_id, P_LIMIT_TEMPERATURE, 25);
    servos.writeByte(wiggle_id, P_LIMIT_TEMPERATURE, 25);

}


int Finger::curl(float percentage, int time){ // 1 = fully extended, 0 = fully curled
    int servoPosition;
    if (out < in){
        servoPosition = (((out - in) * percentage) + in);
    }else {
        servoPosition = (in - ((in - out) * percentage));
    }
    return servos.WritePos(curl_id,  servoPosition,  time);
}

int Finger::wiggle(float percentage, int time){ // 1 = fully right, 0 = fully left
    int servoPosition;
    if (left > right){
        servoPosition = (((left - right) * percentage) + right);
    }else {
        servoPosition = (right - ((right - left) * percentage));
    }
    return servos.WritePos(wiggle_id,  servoPosition,  time);
}

int Finger::get_curl_temp() {
    return servos.ReadTemper(curl_id);
}

int Finger::get_wiggle_temp() {
    return servos.ReadTemper(wiggle_id);
}

int Finger::get_curl_load() {
    return servos.ReadLoad(curl_id);
}

int Finger::get_wiggle_load() {
    return servos.ReadLoad(wiggle_id);
}

float Finger::get_curl_pos() {
    float percentage;
    float servoPosition = servos.ReadPos(curl_id);
    if (out < in){
        percentage = (servoPosition - in)/(out - in);
    } else {
        percentage = (in - servoPosition)/(in - out);
    }
    return percentage;
}

float Finger::get_wiggle_pos() {
    float percentage;
    float servoPosition = servos.ReadPos(wiggle_id);
    if (left > right){
        percentage = (servoPosition - right)/(left - right);
    } else {
        percentage = (right - servoPosition)/(right-left);
    }
    return percentage;
}

//
//int Hand::percentMove(int servoID, float percentage, int time){
//    
//}
//

//
//void Hand::printCurrentPos() {
//    for ( int i = 1; i < 12; i++ ) {
//        std::cout << "Servo #" << i << " at position " << Servos.ReadPos(i) << std::endl;
//    }
//}
//
//void Hand::curlPinky() {
//  Servos.WritePos(ID_PINKY_CURL, 500, 4000);
//  usleep(5000 * USLEEP_MULTIPLIER);
//  Servos.WritePos(ID_PINKY_CURL,0x0000, 3000);
//  usleep(4000 * USLEEP_MULTIPLIER);
//  Servos.WritePos(ID_PINKY_CURL, 800, 2000);
//  usleep(3000 * USLEEP_MULTIPLIER);
//  Servos.WritePos(ID_PINKY_CURL, 0x0000, 1000);
//  usleep(2000 * USLEEP_MULTIPLIER);
//}
