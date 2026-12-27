# Cong thuc rieng: dung pygame-ce (ban game dang dung) thay cho pygame 2.1.0
# cu cua python-for-android (khong dich duoc voi Python moi).
import os
from os.path import join

from pythonforandroid.recipe import CompiledComponentsPythonRecipe
from pythonforandroid.toolchain import current_directory


class PygameCeRecipe(CompiledComponentsPythonRecipe):
    version = '2.5.6'
    url = 'https://github.com/pygame-community/pygame-ce/archive/refs/tags/{version}.tar.gz'

    site_packages_name = 'pygame'
    name = 'pygame'

    depends = ['sdl2', 'sdl2_image', 'sdl2_mixer', 'sdl2_ttf', 'setuptools']
    hostpython_prerequisites = ['setuptools', 'cython']
    call_hostpython_via_targetpython = False
    install_in_hostpython = False

    def prebuild_arch(self, arch):
        super().prebuild_arch(arch)
        with current_directory(self.get_build_dir(arch.arch)):
            setup_template = open(join("buildconfig", "Setup.Android.SDL2.in")).read()

            sdl_mixer_includes = ""
            for d in self.get_recipe('sdl2_mixer', self.ctx).get_include_dirs(arch):
                sdl_mixer_includes += f"-I{d} "
            sdl2_image_includes = ""
            for d in self.get_recipe('sdl2_image', self.ctx).get_include_dirs(arch):
                sdl2_image_includes += f"-I{d} "

            setup_file = setup_template.format(
                sdl_includes=(
                    " -I" + join(self.ctx.bootstrap.build_dir, 'jni', 'SDL', 'include') +
                    " -L" + join(self.ctx.bootstrap.build_dir, "libs", str(arch)) +
                    " -L" + arch.ndk_lib_dir_versioned),
                sdl_ttf_includes="-I" + join(self.ctx.bootstrap.build_dir, 'jni', 'SDL2_ttf'),
                sdl_image_includes=sdl2_image_includes,
                sdl_mixer_includes=sdl_mixer_includes,
                freetype_includes="",
                jpeg_includes="",
                png_includes="",
            )
            open("Setup", "w").write(setup_file)
            # pygame-ce moi dung meson (pyproject.toml): khi cai, pip se goi meson
            # va meson khong biet dang dich cheo cho Android. Doi sang setuptools
            # de pip quay ve setup.py, dung cai Setup o tren.
            t = open("pyproject.toml").read()
            i = t.index("[build-system]")
            j = t.index("\n[", i + 1)
            t = (t[:i] + '[build-system]\nrequires = ["setuptools", "cython"]\n'
                 'build-backend = "setuptools.build_meta:__legacy__"\n' + t[j:])
            open("pyproject.toml", "w").write(t)

    def get_recipe_env(self, arch):
        env = super().get_recipe_env(arch)
        env['USE_SDL2'] = '1'
        env["PYGAME_CROSS_COMPILE"] = "TRUE"
        env["PYGAME_ANDROID"] = "TRUE"
        return env


recipe = PygameCeRecipe()
