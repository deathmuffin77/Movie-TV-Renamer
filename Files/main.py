'''

            Given movie/tv episode file,(ex. 12590266-cyberpunk-edgerunners-2022.S2.E8.1080p
            or 10377864-beware-boiuna-2026[1080p]) returns cleaned up file name with episode title
            (ex. "Cyberpunk Edgerunners (2022) S2 Ep8 Heart  Shinzô" or "Beware Boiuna (2026)")

'''
import requests
import os
import http.client
from pathlib import Path
import json
import sys

def fileNameDecoder(fileName): #returns IMDB ID, Season num, Episode num
    imdbID=""
    sNum=""
    epNum=""
    for char in fileName:
     if char=="-":
      break
     imdbID=imdbID+char
    for char in range(len(fileName)):
     if char<=9:
      continue
     if (fileName[char]=="." and fileName[char+1]=="S"): # Season# Grabber
      sNum=fileName[char+2]
      if fileName[char+3].isdigit()==True:
       sNum=sNum+fileName[char+3]
     if (fileName[char]=="." and fileName[char+1]=="E"): # Episode# Grabber
      epNum=fileName[char+2]
      if fileName[char+3].isdigit()==True:
       epNum=epNum+fileName[char+3]     
      
    return imdbID,sNum,epNum
  
def createJSON(TVID,season,APIKEY): #checks if show's season JSON exists, if doesn't pulls from API, returns JSON path
   fileName=TVID+"season"+season+".json"
   parentpath=Path(__file__).resolve().parent
   episodeJSONpath=parentpath.parent / "Logs" / fileName
   #episodeJSONpath=(Path("/Users/Ian/Desktop/Title Grabber/Logs/"+fileName))
   
   if episodeJSONpath.is_file():
        print("JSON Exists...   " + TVID +" Season " + season)
        #print(episodeJSONpath)
        useAPI= False
        return episodeJSONpath
   else:
        useAPI= True
   if useAPI:
        print("Creating JSON File...   "+TVID +" Season " + season)
        conn = http.client.HTTPSConnection("imdb255.p.rapidapi.com")

        headers = {
            'x-rapidapi-key': APIKEY,
            'x-rapidapi-host': "imdb255.p.rapidapi.com"
        }

        conn.request("GET", "/title/episodes?title_id=tt"+TVID+"&season="+season, headers=headers)

        res = conn.getresponse()
        data = res.read()
        
        with open(episodeJSONpath, 'w') as f:
                    f.write(data.decode("utf-8"))
        print(episodeJSONpath)
        return episodeJSONpath

def checkIfShow (fileName):  #checks if TV show or movie, show=True
    for char in range(len(fileName)):
     if char<=9:
      continue
     if (fileName[char]=="." and fileName[char+1]=="S"):
        return True

def getEpisodeTitle(episodeJSONpath, episode): #queries JSON file for episode title and returns it
    
    with open(episodeJSONpath, 'r') as f:
        d = json.load(f)
    #title=d["results"][int(episode)-1]["title"]
    results = d["results"]
    for e in range(len(results)):
     title=""
     if results[e]["episode"]==int(episode):
        title = results[e]["title"]
        return (title)

def movieRename(fileName): #renames movie files
    newNameList=[]
    year=""
    breakF=False
    for char in range(len(fileName)):
      if(char<=8 and fileName[char].isalpha()==False):
        continue
      if fileName[char+4] =="[":
        year="("+fileName[char:char+4]+")"
        if year[1:5].isdigit():
            break
        else:
            print("Year Error - Not Found")
            year=""
            breakF=True
            breakC=0
      if fileName[char].isalpha():
        if fileName[char-1].isalpha():
            newNameList.append(fileName[char]) 
        else:
            newNameList.append(fileName[char].upper())
      elif fileName[char]=="-":
        newNameList.append(" ")
      elif fileName[char].isdigit():
        newNameList.append(fileName[char])
      if breakF:
        breakC=breakC+1
        if breakC==4:
            break
    if newNameList[0]==" ":
        del newNameList[0]
    newName="".join(newNameList)+year
    return newName

def tvRename(fileName, episodeTitle): #renames TV files
    newNameList=[]
    newNameList2=[]
    year=""
    yearFloat=True
    var=0                       ##
    for char in range(len(fileName)):
      if var==1:                ##
        var=2                   ##
        continue                ##
      if(char<=9):
        if fileName[char+1].isalpha()==False:
         continue
      if fileName[char].isalpha() and yearFloat==True:
        if fileName[char]=="i" and fileName[char+1]=="j":   ###
          var=1                                             ###
          continue                                          ###
        elif fileName[char-1].isalpha():                    ###
          newNameList.append(fileName[char]) 
        else:
          newNameList.append(fileName[char].upper())
      elif fileName[char]=="-":
        newNameList.append(" ")
      elif fileName[char+4] =="." and fileName[char+5] =="S":
        year="("+fileName[char:char+4]+")"
        yearFloat=False
        newNameList2.append("S"+fileName[char+6])
        if fileName[char+7].isdigit():
         newNameList2.append(fileName[char+7])
      elif (fileName[char]=="." and fileName[char+1]=="E"): # Episode# Grabber
         newNameList2.append(" Ep"+fileName[char+2])
         if fileName[char+3].isdigit()==True:
          newNameList2.append(fileName[char+3])            
         break
        
      elif fileName[char].isdigit() and yearFloat==True:
        newNameList.append(fileName[char])
    episodeTitle1=""
    for i in range(len(episodeTitle)):
     if episodeTitle[i]!="/" and episodeTitle[i]!=":" and episodeTitle[i]!="?" and episodeTitle[i]!='"':
        episodeTitle1=episodeTitle1+episodeTitle[i]
    if newNameList[0]==" ":
        del newNameList[0]
    newName="".join(newNameList)+year+" "+"".join(newNameList2)+" "+episodeTitle1
    return (newName)

def main():
    APIKEY = sys.argv[1]
    print("API Key = "+APIKEY)
    print("\n     Files To Name . . .")
    parentpath=Path(__file__).resolve().parent
    moviepath=parentpath.parent / "3.Movies DONE"
    tvpath=parentpath.parent / "2.TV DONE"
    folderpath=parentpath.parent / "1.Renamer"
    for file in folderpath.iterdir():
        print(file.stem)
    print("     Finding JSON Files . . .")
    for file in folderpath.iterdir():
        fileName=file.stem
        imdbID, sNum, epNum = fileNameDecoder(fileName)
        if checkIfShow(fileName):
         array=tvRename(fileName, getEpisodeTitle(createJSON(imdbID,sNum,APIKEY), epNum))+file.suffix
         newFilePath=Path(file.parent, f"{array}{file.suffix}")
         moveFilePath=tvpath / array
         if moveFilePath.is_file()==False:
            file.rename(newFilePath)
            newFilePath.replace(moveFilePath)
         else:
            print("Name Error - Duplicate")
            continue
        else:
         array=movieRename(fileName)+file.suffix
         newFilePath=Path(file.parent, f"{array}{file.suffix}")
         moveFilePath=moviepath / array
         if moveFilePath.is_file()==False:
            file.rename(newFilePath)
            newFilePath.replace(moveFilePath)
         else:
            print("Name Error - Duplicate")
            continue
    print("     Rejects . . .")
    for file in folderpath.iterdir():
     print(file.stem)
    print("     Movies . . .")
    for file in moviepath.iterdir():
     print(file.stem)
    print("     TV . . .")
    for file in tvpath.iterdir():
     print(file.stem)
    
main()
'''
'''