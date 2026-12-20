#!/usr/bin/env python
# -*- coding: utf-8 -*-

from conan import ConanFile
from conan.tools.cmake import CMake, CMakeToolchain, CMakeDeps
from conan.tools.files import get, replace_in_file, collect_libs, patch, copy
import os
import fnmatch


class CeguiConan(ConanFile):
    name = "cegui"
    version = "0.8.x-20200518"
    url = "http://github.com/sixten-hilborn/conan-recipes"
    homepage = "https://github.com/cegui/cegui"
    description = "Crazy Eddie's GUI library is a versatile, fast, adjustable, multi-platform, C++ library for creating graphical user interfaces for games and rendering applications "

    # Indicates License type of the packaged library
    license = "https://opensource.org/licenses/mit-license.php"

    # Options may need to change depending on the packaged library. 
    settings = "os", "arch", "compiler", "build_type"
    options = {
        "shared": [True, False],
        "fPIC": [True, False],
        "with_ogre": [True, False],
        "with_ois": [True, False],
        "with_opengl": [True, False],
        "with_opengl3": [True, False],
        "with_opengles": [True, False],
        "with_sdl": [True, False],
        "build_static_factory_module": [True, False],
    }
    default_options = {
        "shared": True,
        "fPIC": True,
        "with_ogre": False,
        "with_ois": False,
        "with_opengl": False,
        "with_opengl3": False,
        "with_opengles": False,
        "with_sdl": False,
        "build_static_factory_module": True,
    }

    # Use version ranges for dependencies unless there's a reason not to
    requires = (
        "freetype/2.15.0",
        "libxml2/2.15.4",
    )

    exports_sources = ["patches/**"]

    short_paths = True

    def configure(self):
        if self.options.shared:
            self.options.rm_safe("build_static_factory_module")

    def requirements(self):
        #self.requires("zlib/1.2.12", override=True)
        if self.options.with_ogre:
            self.requires("ogre/1.11.6@sixten-hilborn/stable")
        if self.options.with_ois:
            self.requires("ois/1.5.1")
        if self.options.with_sdl:
            self.requires("sdl/2.32.10")
            self.requires("sdl_image/2.8.12")
        else:
            self.requires("freeimage/3.18.0")
        if self.options.with_opengl or self.options.with_opengl3 or self.options.with_opengles:
            self.requires("glew/2.2.0", transitive_headers=True)
            self.requires("glm/1.0.3")
            # self.requires("glfw/3.4")  # only used for samples, not needed for library


    def source(self):
        commit_id = 'c288602aa95affdab831468ba0a2b34fa1751a6a'
        get(self, f"https://github.com/cegui/cegui/archive/{commit_id}.zip", strip_root=True)

    def generate(self):
        tc = CMakeToolchain(self)
        tc.variables['CMAKE_POSITION_INDEPENDENT_CODE'] = self.options.fPIC
        tc.variables['CEGUI_MODULE_INSTALL_DIR'] = 'lib'
        tc.variables['CEGUI_SAMPLES_ENABLED'] = False
        tc.variables['CEGUI_BUILD_PYTHON_MODULES'] = False
        tc.variables['CEGUI_BUILD_APPLICATION_TEMPLATES'] = False
        tc.variables['CEGUI_HAS_FREETYPE'] = True
        tc.variables['CEGUI_BUILD_XMLPARSER_EXPAT'] = False
        tc.variables['CEGUI_BUILD_XMLPARSER_XERCES'] = False
        tc.variables['CEGUI_BUILD_XMLPARSER_LIBXML2'] = True
        tc.variables['CEGUI_BUILD_XMLPARSER_RAPIDXML'] = False
        tc.variables['CEGUI_BUILD_XMLPARSER_TINYXML'] = False
        tc.variables['CEGUI_BUILD_XMLPARSER_TINYXML2'] = False

        tc.variables['CEGUI_OPTION_DEFAULT_IMAGECODEC'] = 'SDL2ImageCodec' if self.options.with_sdl else 'FreeImageImageCodec'
        tc.variables['CEGUI_BUILD_IMAGECODEC_SILLY'] = False
        tc.variables['CEGUI_BUILD_IMAGECODEC_DEVIL'] = False
        tc.variables['CEGUI_BUILD_IMAGECODEC_FREEIMAGE'] = not self.options.with_sdl
        tc.variables['CEGUI_BUILD_IMAGECODEC_CORONA'] = False
        tc.variables['CEGUI_BUILD_IMAGECODEC_STB'] = False
        tc.variables['CEGUI_BUILD_IMAGECODEC_TGA'] = False
        tc.variables['CEGUI_BUILD_IMAGECODEC_PVR'] = False
        tc.variables['CEGUI_BUILD_IMAGECODEC_SDL2'] = self.options.with_sdl

        tc.variables['CEGUI_BUILD_RENDERER_NULL'] = True
        tc.variables['CEGUI_BUILD_RENDERER_OPENGL'] = self.options.with_opengl
        tc.variables['CEGUI_BUILD_RENDERER_OPENGL3'] = self.options.with_opengl3
        tc.variables['CEGUI_BUILD_RENDERER_OPENGLES'] = self.options.with_opengles
        tc.variables['CEGUI_BUILD_RENDERER_OGRE'] = self.options.with_ogre
        tc.variables['CEGUI_BUILD_RENDERER_IRRLICHT'] = False
        tc.variables['CEGUI_BUILD_RENDERER_DIRECTFB'] = False
        tc.variables['CEGUI_BUILD_RENDERER_DIRECT3D9'] = False
        tc.variables['CEGUI_BUILD_RENDERER_DIRECT3D10'] = False
        tc.variables['CEGUI_BUILD_RENDERER_DIRECT3D11'] = False

        tc.variables['CEGUI_BUILD_LUA_MODULE'] = False
        tc.variables['CEGUI_BUILD_LUA_GENERATOR'] = False
        tc.variables['CEGUI_BUILD_PYTHON_MODULES'] = False

        tc.variables['CEGUI_USE_FRIBIDI'] = False
        tc.variables['CEGUI_USE_MINIBIDI'] = False

        tc.variables['CEGUI_BUILD_TESTS'] = False
        tc.variables['CEGUI_BUILD_PERFORMANCE_TESTS'] = False
        tc.variables['CEGUI_BUILD_DATAFILES_TEST'] = False

        if not self.options.shared:
            tc.variables['CEGUI_BUILD_STATIC_CONFIGURATION'] = True
            tc.variables['CEGUI_BUILD_STATIC_FACTORY_MODULE'] = self.options.build_static_factory_module
        # Help CMake find OGRE
        if self.options.with_ogre:
            tc.variables['OGRE_HOME'] = self.dependencies["ogre"].package_path.as_posix()
        tc.cache_variables["CMAKE_POLICY_VERSION_MINIMUM"] = "3.5" # CMake 4 support
        tc.generate()

        deps = CMakeDeps(self)
        deps.generate()

    def build(self):
        self._apply_patches('patches', self.source_folder)

        # Avoid searching for dependencies that don't use
        self._need_cmake_find_package('PCRE', False)
        self._need_cmake_find_package('Minizip', False)
        self._need_cmake_find_package('Fribidi', False)
        self._need_cmake_find_package('OpenGL', self.options.with_opengl or self.options.with_opengl3 or self.options.with_opengles)
        self._need_cmake_find_package('GLEW', self.options.with_opengl or self.options.with_opengl3 or self.options.with_opengles)
        self._need_cmake_find_package('GLM', self.options.with_opengl or self.options.with_opengl3 or self.options.with_opengles)
        self._need_cmake_find_package('GLFW', False)
        self._need_cmake_find_package('GLFW3', False)
        self._need_cmake_find_package('SDL2', self.options.with_sdl)
        self._need_cmake_find_package('SDL2_image', self.options.with_sdl)
        self._need_cmake_find_package('SFML', False)
        self._need_cmake_find_package('DirectXSDK', False)
        self._need_cmake_find_package('D3DX11Effects', False)
        self._need_cmake_find_package('Irrlicht', False)
        self._need_cmake_find_package('OIS', self.options.with_ois)
        self._need_cmake_find_package('DirectFB', False)
        self._need_cmake_find_package('Epoxy', False)
        self._need_cmake_find_package('OpenGLES', self.options.with_opengles)
        self._need_cmake_find_package('EXPAT', False)
        self._need_cmake_find_package('XercesC', False)
        self._need_cmake_find_package('TinyXML', False)
        self._need_cmake_find_package('TinyXML2', False)
        self._need_cmake_find_package('RapidXML', False)
        self._need_cmake_find_package('DevIL', False)
        self._need_cmake_find_package('FreeImage', not self.options.with_sdl)
        self._need_cmake_find_package('SILLY', False)
        self._need_cmake_find_package('Corona', False)
        self._need_cmake_find_package('PVRTools', False)
        self._need_cmake_find_package('Lua51', False)
        self._need_cmake_find_package('TOLUAPP', False)
        self._need_cmake_find_package('PythonInterp', False)
        self._need_cmake_find_package('PythonVersion', False)
        self._need_cmake_find_package('Boost', False)
        self._need_cmake_find_package('Doxygen', False)
        self._need_cmake_find_package('GTK2', False)

        replace_in_file(self, f'{self.source_folder}/CMakeLists.txt', 'if(${OGRE_FOUND})', '''if(${OGRE_FOUND})
        if(NOT DEFINED CEGUI_FOUND_OGRE_VERSION_MAJOR)
            string(REPLACE "." ";" OGRE_VERSION_LIST ${OGRE_VERSION})
            list(GET OGRE_VERSION_LIST 0 CEGUI_FOUND_OGRE_VERSION_MAJOR)
            list(GET OGRE_VERSION_LIST 1 CEGUI_FOUND_OGRE_VERSION_MINOR)
            list(GET OGRE_VERSION_LIST 2 CEGUI_FOUND_OGRE_VERSION_PATCH)
        endif()''')

        replace_in_file(self, f'{self.source_folder}/CMakeLists.txt', 'if(NOT ${OGRE_FOUND})', '''if(NOT ${OGRE_FOUND})
            find_package(OGRE)
        endif()
        if(NOT ${OGRE_FOUND})''')

        # Help CMake find the libxml2 library file
        replace_in_file(self, f'{self.source_folder}/CMakeLists.txt', 'find_package(LibXml2)', 'find_package(libxml2 REQUIRED)')
        replace_in_file(self, f'{self.source_folder}/CMakeLists.txt', '${LIBXML2_FOUND}', '${libxml2_FOUND}')

        # Remove VS snprintf workaround
        if self.settings.compiler == 'msvc' and int(str(self.settings.compiler.version)) >= 14:
            replace_in_file(self, f'{self.source_folder}/cegui/include/CEGUI/PropertyHelper.h', '#define snprintf _snprintf', '')

        # Fix issue in FindOgre.cmake when temporary altering CMAKE_FIND_LIBRARY_PREFIXES
        # causing find_library inside CMakeDeps-generated files to fail
        replace_in_file(self, f'{self.source_folder}/cmake/FindOgre.cmake',
            'set(TMP_CMAKE_LIB_PREFIX ${CMAKE_FIND_LIBRARY_PREFIXES})',
            'set(TMP_CMAKE_LIB_PREFIX "${CMAKE_FIND_LIBRARY_PREFIXES}")'
        )
        replace_in_file(self, f'{self.source_folder}/cmake/FindOgre.cmake',
            'set(CMAKE_FIND_LIBRARY_PREFIXES ${TMP_CMAKE_LIB_PREFIX})',
            'set(CMAKE_FIND_LIBRARY_PREFIXES "${TMP_CMAKE_LIB_PREFIX}")'
        )

        # Fix casing for package names
        self._patch_dependency_casing('cegui/src/ImageCodecModules/FreeImage/CMakeLists.txt', new_name='freeimage')
        self._patch_dependency_casing('cegui/src/CMakeLists.txt', new_name='freetype')
        self._patch_dependency_casing('cegui/src/ImageCodecModules/SDL2/CMakeLists.txt', old_name="SDL2IMAGE", new_name='SDL2_image')
        self._patch_dependency_casing('cegui/src/RendererModules/OpenGL/CMakeLists.txt', new_name='glm')
        self._patch_dependency_casing('cegui/src/RendererModules/OpenGL/CMakeLists.txt', new_name='glew')

        # Fix static build issue in Libxml2 module
        replace_in_file(self, f'{self.source_folder}/cegui/include/CEGUI/XMLParserModules/Libxml2/XMLParser.h',
            '#if defined( __WIN32__ ) || defined( _WIN32 )',
            '#if (defined( __WIN32__ ) || defined( _WIN32 )) && !defined(CEGUI_STATIC)')

        cmake = CMake(self)
        cmake.configure()
        cmake.build()


    def package(self):
        # If the CMakeLists.txt has a proper install method, the steps below may be redundant
        # If so, you can replace all the steps below with the word "pass"
        copy(self, pattern="LICENSE", dst=os.path.join(self.package_folder, "licenses"), src=self.source_folder)
        copy(self, pattern="*", dst=os.path.join(self.package_folder, "include", "CEGUI"), src=os.path.join(self.source_folder, "cegui", "include", "CEGUI"))
        copy(self, pattern="*", dst=os.path.join(self.package_folder, "include", "CEGUI"), src=os.path.join(self.build_folder, "cegui", "include", "CEGUI"))
        if self.options.shared:
            copy(self, pattern="*.dll", dst=os.path.join(self.package_folder, "bin"), src=self.build_folder, keep_path=False)
            copy(self, pattern="*.lib", dst=os.path.join(self.package_folder, "lib"), src=self.build_folder, keep_path=False)
            copy(self, pattern="*.so*", dst=os.path.join(self.package_folder, "lib"), src=self.build_folder, keep_path=False)
            copy(self, pattern="*.dylib", dst=os.path.join(self.package_folder, "lib"), src=self.build_folder, keep_path=False)
        else:
            copy(self, pattern="*.a", dst=os.path.join(self.package_folder, "lib"), src=self.build_folder, keep_path=False)
            copy(self, pattern="*_Static.lib", dst=os.path.join(self.package_folder, "lib"), src=self.build_folder, keep_path=False)


    def package_info(self):
        self.cpp_info.libs = collect_libs(self)
        if not self.options.shared:
            self.cpp_info.defines.append('CEGUI_STATIC')
            if self.settings.os == 'Windows':
                self.cpp_info.system_libs.append('Winmm')


    def _apply_patches(self, source, dest):
        for root, _dirnames, filenames in os.walk(source):
            for filename in fnmatch.filter(filenames, '*.patch'):
                patch_file = os.path.join(root, filename)
                dest_path = os.path.join(dest, os.path.relpath(root, source))
                patch(self, base_path=dest_path, patch_file=patch_file)


    def _patch_dependency_casing(self, relative_file, new_name, old_name=None):
        if old_name is None:
            old_name = new_name.upper()
        target = '${CEGUI_TARGET_NAME}'
        replace_in_file(self, f'{self.source_folder}/{relative_file}',
            f'cegui_add_dependency({target} {old_name}',
            f'cegui_add_dependency({target} {new_name}'
        )

    def _need_cmake_find_package(self, package_name, flag = False, relative_file = 'CMakeLists.txt'):
        if flag:
            replace_in_file(self, f'{self.source_folder}/{relative_file}',
                f'find_package({package_name})',
                f'find_package({package_name} REQUIRED)'
            )
        else:
            self._comment_out(relative_file, f'find_package({package_name}')

    def _comment_out(self, relative_file, line_to_comment):
        replace_in_file(self, f'{self.source_folder}/{relative_file}',
            line_to_comment,
            f'#{line_to_comment}'
        )
