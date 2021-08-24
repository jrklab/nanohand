INCLUDE = -I src/cpp
CFLAGS = -O3 -Wall -Werror $(INCLUDE)

CPP_SRC = $(shell find src/cpp -type f \( -iname "*.cpp" ! -iname "main.cpp" \) )
CPP_HDR = $(shell find src/cpp -type f \( -iname "*.h" \) )
CPP_OBJ = $(patsubst src/cpp/%.cpp, .build/cpp/%.o, $(CPP_SRC))
CPP_LIB = lib/libHamsaFirmware.so

DYFLAGS = -shared -fPIC
LDFLAGS = -Llib $(patsubst lib/lib%.so, -l%, $(CPP_LIB)) -Wl,-rpath,$(shell pwd)/lib

PY_BINDER = src/binding/binder.cpp
PY_MOD = firmware
PY_LIB = src/hamsa/$(PY_MOD)$(shell python3-config --extension-suffix)

BINDIR = bin
BINARY = make_go

PY_LIB_DIR = $(word 1,$(shell python3 -c "import sys;[print(i) for i in sys.path if ('home' in i) and i.endswith('site-packages')]"))

all : $(PY_MOD)

$(CPP_LIB): $(CPP_SRC) $(CPP_HDR)
	mkdir -p $(dir $@)
	$(CXX) $(CFLAGS) $(DYFLAGS) $(filter %.cpp, $^) -o $@

$(PY_MOD) : $(PY_LIB)

$(PY_LIB) : $(CPP_LIB) $(PY_BINDER)
	mkdir -p $(dir $@)
	$(CXX) $(CFLAGS) $(DYFLAGS) `python3 -m pybind11 --includes` -o $@ $(PY_BINDER) $(LDFLAGS)

$(BINARY) : $(CPP_OBJ) src/cpp/main.cpp
	$(CXX) $(CFLAGS) -o $@ $^

.build/cpp/%.o: src/cpp/%.cpp
	mkdir -p $(dir $@)
	$(CXX) -c $(CFLAGS) -o $@ $<

install : $(PY_MOD)
ifneq ("$(wildcard $(PY_LIB_DIR))","")
	cp $(PY_LIB) $(PY_LIB_DIR)
else
	$(error Unable to find local installation directory)
endif

uninstall :
	rm $(PY_LIB_DIR)/$(notdir $(PY_LIB))

clean :
	rm -rf .build lib $(BINARY) $(PY_LIB)

.PHONY : all install clean $(PY_MOD)
