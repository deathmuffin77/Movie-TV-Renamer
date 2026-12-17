import os
from pathlib import Path
import sys


def findSpot(fileName, findString, length):
 for char in range(len(fileName)):
    if char<=len(fileName)-length and fileName[char:char+length] == findString:
        return char
 return -1

def createNew(fileName, spot, replaceArray, length):
 fileArray=list(fileName)
 if spot != -1:
    fileArray[spot:spot+length] = replaceArray[0:]
    return ("".join(fileArray))
 else: return (fileName)

def renameFile(file, newString):
 newFilePath=Path(file.parent, f"{newString}{file.suffix}")
 file.rename(newFilePath) 

def main():
 parentpath=Path(__file__).resolve().parent
 tweakerpath=parentpath.parent / "6.Tweaker"
 print("     Files in folder . . .")
 
 for file in tweakerpath.iterdir():
    print(file.stem+file.suffix)
 findString = input("\n     String to find . . .\n          ")
 length=len(findString)
 replaceArray = list(input("\n     String to replace . . .\n          "))
 proceedBoolean = False
 
 for file in tweakerpath.iterdir():
    fileName=file.stem
    spot=findSpot(fileName, findString, length)
    newString=createNew(fileName, spot, replaceArray, length)
    if proceedBoolean == False:
        print("\n     Preview . . .\n"+fileName+"\n"+newString)
        if input("\n     Proceed . . ? 'y'\n         ")=="y":
            renameFile(file, newString)
            proceedBoolean = True
        else: break
    else: renameFile(file, newString)
 print("\n     Completed Files . . .")
 for file in tweakerpath.iterdir():
    print(file.stem+file.suffix)
main()