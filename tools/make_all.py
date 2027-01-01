"""Regenerate everything from the original: pictures and messages -> ISO. make_all.py OUT.iso (inside build/)
The chains touch different files, so they run side by side; the ISO is written only if all succeed."""
import os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def run(*a):subprocess.run([sys.executable,'-I',os.path.join(R,'tools',a[0]),*a[1:]],cwd=R,check=True)
def chain(c):
    for s in c:run(s)
if __name__=='__main__':
    # shell pictures | start-up pictures, then messages (both edit SLPS_251.65), then program pictures and the stories | game pictures | Time Crisis | gallery and Extra Stage
    with ThreadPoolExecutor(5) as ex:list(ex.map(chain,(('shellart.py',),('bootart.py','messages.py','progart.py','mcart.py','gametext.py','banners.py','story1.py','story2.py'),('gunpairs.py','gunart.py','pb3art.py'),('tcart.py',),('galart.py',))))
    run('brand.py','--sheet')   # Point Blank names and logos, over everything above
    run('splash.py')            # translator's splash in the opening movie
    run('build.py',sys.argv[1])
