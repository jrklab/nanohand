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

