# Depuis cpp_lib/build : make  |  make clean
# Prérequis : g++ (MinGW/MSYS2) et GNU make

CXX      = g++
OMPFLAGS = -fopenmp
CXXFLAGS = -std=c++17 -Wall -O3 $(OMPFLAGS) -I../include -I../tools
LDFLAGS  = $(OMPFLAGS)

SRCDIR   = ../src
TOOLSDIR = ../tools

LIB_SOURCES = classification_lineaire.cpp \
              regression_lineaire.cpp \
              msv.cpp \
              rbf.cpp \
              algorithme_personnalise.cpp \
              utilitaires_csv.cpp \
              lancer_taches.cpp

ML_CORE_BRIDGE = ml_core_bridge.o

LIB_OBJECTS = $(notdir $(LIB_SOURCES:.cpp=.o))
PMC_OBJECTS = pmc_tanh.o pmc_relu.o pmc_sigm.o
TOOL_OBJECTS = ml_classif.o ml_regression.o ml_msv.o ml_rbf.o \
               ml_pmc.o ml_pmc_relu.o ml_pmc_sigm.o ml_custom.o ml_runner.o

TARGET_LIB  = libml.a
BINAIRES = ml_classif ml_regression ml_msv ml_rbf \
           ml_pmc ml_pmc_relu ml_pmc_sigm ml_custom ml_runner

# Bibliothèque dynamique pour Python (syllabus : C++ manipulé depuis Python)
ifeq ($(OS),Windows_NT)
  ML_CORE_LIB = ml_core.dll
else
  ML_CORE_LIB = libml_core.so
endif

.PHONY: all clean $(BINAIRES) ml_core_lib

all: $(TARGET_LIB) $(BINAIRES) ml_core_lib

$(TARGET_LIB): $(LIB_OBJECTS)
	ar rcs $@ $(LIB_OBJECTS)

$(LIB_OBJECTS) $(PMC_OBJECTS): %.o: $(SRCDIR)/%.cpp
	$(CXX) $(CXXFLAGS) -c $< -o $@

$(TOOL_OBJECTS): %.o: $(TOOLSDIR)/%.cpp
	$(CXX) $(CXXFLAGS) -c $< -o $@

ml_classif: ml_classif.o $(TARGET_LIB)
	$(CXX) $(CXXFLAGS) -o $@ ml_classif.o -L. -lml $(LDFLAGS)

ml_regression: ml_regression.o $(TARGET_LIB)
	$(CXX) $(CXXFLAGS) -o $@ ml_regression.o -L. -lml $(LDFLAGS)

ml_msv: ml_msv.o $(TARGET_LIB)
	$(CXX) $(CXXFLAGS) -o $@ ml_msv.o -L. -lml $(LDFLAGS)

ml_rbf: ml_rbf.o $(TARGET_LIB)
	$(CXX) $(CXXFLAGS) -o $@ ml_rbf.o -L. -lml $(LDFLAGS)

ml_pmc: ml_pmc.o pmc_tanh.o $(TARGET_LIB)
	$(CXX) $(CXXFLAGS) -o $@ ml_pmc.o pmc_tanh.o -L. -lml $(LDFLAGS)

ml_pmc_relu: ml_pmc_relu.o pmc_relu.o $(TARGET_LIB)
	$(CXX) $(CXXFLAGS) -o $@ ml_pmc_relu.o pmc_relu.o -L. -lml $(LDFLAGS)

ml_pmc_sigm: ml_pmc_sigm.o pmc_sigm.o $(TARGET_LIB)
	$(CXX) $(CXXFLAGS) -o $@ ml_pmc_sigm.o pmc_sigm.o -L. -lml $(LDFLAGS)

ml_custom: ml_custom.o $(TARGET_LIB)
	$(CXX) $(CXXFLAGS) -o $@ ml_custom.o -L. -lml $(LDFLAGS)

$(ML_CORE_BRIDGE): $(SRCDIR)/ml_core_bridge.cpp
	$(CXX) $(CXXFLAGS) -DML_CORE_BUILD_SHARED -c $< -o $@

ml_core_lib: $(ML_CORE_LIB)

$(ML_CORE_LIB): $(ML_CORE_BRIDGE) $(TARGET_LIB)
	$(CXX) -shared -o $@ $(ML_CORE_BRIDGE) -L. -lml $(LDFLAGS)

ml_runner: ml_runner.o $(TARGET_LIB)
	$(CXX) $(CXXFLAGS) -o $@ ml_runner.o -L. -lml $(LDFLAGS)

clean:
	$(RM) $(LIB_OBJECTS) $(PMC_OBJECTS) $(ML_CORE_BRIDGE) \
	      $(TOOL_OBJECTS) $(TARGET_LIB) $(BINAIRES) $(BINAIRES:=.exe) \
	      ml_core.dll libml_core.so libml_core.dylib
