"""Run the Vanguard preview from the verified original STL."""
import argparse
from pathlib import Path
import shutil
import subprocess

from fetch_cad import fetch


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--blender', default='blender', help='Blender executable or full path')
    parser.add_argument('--gpu', default='4090', help='CUDA device name substring')
    parser.add_argument('--out', type=Path, default=Path('build/run'))
    parser.add_argument('--frames', type=int, nargs='+', help='Optional zero-based preview frame indices')
    args = parser.parse_args()
    blender = shutil.which(args.blender)
    if not blender:
        parser.error('Blender was not found. Add it to PATH or specify --blender.')
    cad = args.out / 'assets' / 'bath_boat_mk2.stl'
    render = Path(__file__).with_name('render.py')
    command = [blender, '-b', '--factory-startup', '--python-exit-code', '1', '-P', str(render), '--',
               '--cad', str(cad), '--out', str(args.out), '--gpu', args.gpu, '--preview']
    if args.frames:
        command += ['--frames', *map(str, args.frames)]
    try:
        fetch(cad)
        subprocess.run(command, check=True, timeout=300)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(1, f'{exc}\n')


if __name__ == '__main__':
    main()
