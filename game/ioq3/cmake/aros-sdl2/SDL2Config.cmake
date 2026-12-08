# SDL2 package for the AROS cross-build, answered by pkg-config.
#
# ioq3's cmake/libraries/sdl.cmake calls find_package(SDL2 REQUIRED) in config
# mode and consumes SDL2_LIBRARIES, SDL2_INCLUDE_DIRS and SDL2_CFLAGS_OTHER. A
# bare lookup resolves the *host* SDL2: the AROS toolchain file leaves
# CMAKE_FIND_ROOT_PATH_MODE_PACKAGE unset, so config-mode lookups escape the
# sysroot. Point find_package at this directory with -DSDL2_DIR, and name the
# AROS pkg-config in PKG_CONFIG so the target sdl2.pc is the one read.

find_package(PkgConfig REQUIRED)

pkg_check_modules(SDL2 REQUIRED IMPORTED_TARGET sdl2)

if(NOT TARGET SDL2::SDL2)
    add_library(SDL2::SDL2 ALIAS PkgConfig::SDL2)
endif()

# The imported target carries the include dirs, library dirs and libraries
# sdl2.pc lists, so link against it rather than a single library file.
set(SDL2_LIBRARIES SDL2::SDL2)
