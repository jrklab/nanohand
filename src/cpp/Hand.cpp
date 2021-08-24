#include "Hand.h"

Hand::Hand() {
    Servos = SCServo();
    thumb = Finger(Servos, Fingers_Enum::THUMB);
    index = Finger(Servos, Fingers_Enum::INDEX);
    middle = Finger(Servos, Fingers_Enum::MIDDLE);
    ring = Finger(Servos, Fingers_Enum::RING);
    pinky = Finger(Servos, Fingers_Enum::PINKY);
    wrist = Wrist(Servos);
}

void Hand::setup_servos() {
  Servos.EnableTorque(1, 1);
  usleep(100 * USLEEP_MULTIPLIER);
}

int Hand::idle() {
    // Do wrist then thumb then fingers to avoid conflict
    // TODO: check ack

    wrist.curl(.5,1000);
    usleep(1000 * USLEEP_MULTIPLIER);

    thumb.curl(1.0, 1000);
    thumb.wiggle(0.0, 1000);
    usleep(1000 * USLEEP_MULTIPLIER);

    pinky.curl(1.0, 1000);
    pinky.wiggle(0.5, 1000);
    ring.curl(1.0, 1000);
    ring.wiggle(0.5, 1000);
    middle.curl(1.0, 1000);
    middle.wiggle(0.5, 1000);
    index.curl(1.0, 1000);
    index.wiggle(0.5, 1000);
    usleep(1000 * USLEEP_MULTIPLIER);
    return 1;
}

void Hand::say_no() {
    idle();
    pinky.curl(0.0, 1000);
    ring.curl(0.0, 1000);
    middle.curl(0.0, 1000);
    usleep(400 * USLEEP_MULTIPLIER);
    thumb.wiggle(0.93, 1000);
    thumb.curl(0, 1000);
    usleep(1000 * USLEEP_MULTIPLIER);
    index.wiggle(0.0, 1000);
    usleep(1000 * USLEEP_MULTIPLIER);
    index.wiggle(1.0, 1000);
    usleep(1000 * USLEEP_MULTIPLIER);
    index.wiggle(0.0, 1000);
    usleep(1000 * USLEEP_MULTIPLIER);
    index.wiggle(1.0, 1000);
    usleep(1000 * USLEEP_MULTIPLIER);
    index.wiggle(0.0, 1000);
    usleep(1000 * USLEEP_MULTIPLIER);
    index.wiggle(1.0, 1000);
    usleep(1000 * USLEEP_MULTIPLIER);
    index.wiggle(0.5, 1000);
    usleep(3000 * USLEEP_MULTIPLIER);
    idle();
}

int Hand::curl_pinky(float percentage, int time){
    return pinky.curl(percentage, time);
}
int Hand::wiggle_pinky(float percentage, int time){
    return pinky.wiggle(percentage, time);
}
int Hand::curl_ring(float percentage, int time){
    return ring.curl(percentage, time);
}
int Hand::wiggle_ring(float percentage, int time){
    return ring.wiggle(percentage, time);
}
int Hand::curl_middle(float percentage, int time){
    return middle.curl(percentage, time);
}
int Hand::wiggle_middle(float percentage, int time){
    return middle.wiggle(percentage, time);
}
int Hand::curl_index(float percentage, int time){
    return index.curl(percentage, time);
}
int Hand::wiggle_index(float percentage, int time){
    return index.wiggle(percentage, time);
}
int Hand::curl_thumb(float percentage, int time){
    return thumb.curl(percentage, time);
}
int Hand::wiggle_thumb(float percentage, int time){
    return thumb.wiggle(percentage, time);
}
int Hand::curl_wrist(float percentage, int time){
    return wrist.curl(percentage, time);
}


int Hand::curl_pinky_heat(){
    return pinky.get_curl_temp();
}
int Hand::wiggle_pinky_heat(){
    return pinky.get_wiggle_temp();
}
int Hand::curl_ring_heat(){
    return ring.get_curl_temp();
}
int Hand::wiggle_ring_heat(){
    return ring.get_wiggle_temp();
}
int Hand::curl_middle_heat(){
    return middle.get_curl_temp();
}
int Hand::wiggle_middle_heat(){
    return middle.get_wiggle_temp();
}
int Hand::curl_index_heat(){
    return index.get_curl_temp();
}
int Hand::wiggle_index_heat(){
    return index.get_wiggle_temp();
}
int Hand::curl_thumb_heat(){
    return thumb.get_curl_temp();
}
int Hand::wiggle_thumb_heat(){
    return thumb.get_wiggle_temp();
}
int Hand::wrist_heat(){
    return wrist.get_temp();
}


int Hand::curl_pinky_load(){
    return pinky.get_curl_load();
}
int Hand::wiggle_pinky_load(){
    return pinky.get_wiggle_load();
}
int Hand::curl_ring_load(){
    return ring.get_curl_load();
}
int Hand::wiggle_ring_load(){
    return ring.get_wiggle_load();
}
int Hand::curl_middle_load(){
    return middle.get_curl_load();
}
int Hand::wiggle_middle_load(){
    return middle.get_wiggle_load();
}
int Hand::curl_index_load(){
    return index.get_curl_load();
}
int Hand::wiggle_index_load(){
    return index.get_wiggle_load();
}
int Hand::curl_thumb_load(){
    return thumb.get_curl_load();
}
int Hand::wiggle_thumb_load(){
    return thumb.get_wiggle_load();
}
int Hand::wrist_load(){
    return wrist.get_load();
}

float Hand::curl_pinky_pos(){
    return pinky.get_curl_pos();
}
float Hand::wiggle_pinky_pos(){
    return pinky.get_wiggle_pos();
}
float Hand::curl_ring_pos(){
    return ring.get_curl_pos();
}
float Hand::wiggle_ring_pos(){
    return ring.get_wiggle_pos();
}
float Hand::curl_middle_pos(){
    return middle.get_curl_pos();
}
float Hand::wiggle_middle_pos(){
    return middle.get_wiggle_pos();
}
float Hand::curl_index_pos(){
    return index.get_curl_pos();
}
float Hand::wiggle_index_pos(){
    return index.get_wiggle_pos();
}
float Hand::curl_thumb_pos(){
    return thumb.get_curl_pos();
}
float Hand::wiggle_thumb_pos(){
    return thumb.get_wiggle_pos();
}
float Hand::wrist_pos(){
    return wrist.get_pos();
}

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
