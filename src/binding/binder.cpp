#include <pybind11/pybind11.h>
#include "Hand.h"
namespace py = pybind11;

PYBIND11_MODULE(firmware, m) {

    py::class_<Hand>(m, "Hand")
        .def(py::init<>())
        .def("setup_servos", &Hand::setup_servos)

        .def("curl_pinky", &Hand::curl_pinky)
        .def("wiggle_pinky", &Hand::wiggle_pinky)
        .def("curl_ring", &Hand::curl_ring)
        .def("wiggle_ring", &Hand::wiggle_ring)
        .def("curl_middle", &Hand::curl_middle)
        .def("wiggle_middle", &Hand::wiggle_middle)
        .def("curl_index", &Hand::curl_index)
        .def("wiggle_index", &Hand::wiggle_index)
        .def("curl_thumb", &Hand::curl_thumb)
        .def("wiggle_thumb", &Hand::wiggle_thumb)
        .def("curl_wrist", &Hand::curl_wrist)

        .def("curl_pinky_pos", &Hand::curl_pinky_pos)
        .def("wiggle_pinky_pos", &Hand::wiggle_pinky_pos)
        .def("curl_ring_pos", &Hand::curl_ring_pos)
        .def("wiggle_ring_pos", &Hand::wiggle_ring_pos)
        .def("curl_middle_pos", &Hand::curl_middle_pos)
        .def("wiggle_middle_pos", &Hand::wiggle_middle_pos)
        .def("curl_index_pos", &Hand::curl_index_pos)
        .def("wiggle_index_pos", &Hand::wiggle_index_pos)
        .def("curl_thumb_pos", &Hand::curl_thumb_pos)
        .def("wiggle_thumb_pos", &Hand::wiggle_thumb_pos)
        .def("wrist_pos", &Hand::wrist_pos);

}
