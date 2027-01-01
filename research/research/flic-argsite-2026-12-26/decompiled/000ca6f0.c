===== FUNCTION @ 000ca6f0 ===== (GhidraScript)  

/* CSimAuxiliaryInput::updateCurrentPlaylistMetadata(CPlaylist*) */

void __thiscall
CSimAuxiliaryInput::updateCurrentPlaylistMetadata(CSimAuxiliaryInput *this,CPlaylist *param_1)

{
  undefined4 uVar1;
  CTrackInfo **ppCVar2;
  uint uVar3;
  int local_14;
  string *local_10;
  uint local_c;
  
  if (fbPrettyFunction == '\0') {
    uVar1 = CPlaylist::size();
    implFBLog(0,4,"updateCurrentPlaylistMetadata",0xb4c,&DAT_00161158,"updating %ld media files...",
              uVar1);
  }
  else {
    uVar1 = CPlaylist::size();
    implFBLog(0,4,"void CSimAuxiliaryInput::updateCurrentPlaylistMetadata(CPlaylist*)",0xb4c,
              &DAT_00161158,"updating %ld media files...",uVar1);
  }
  local_c = 0;
  while (uVar3 = CPlaylist::size(), local_c < uVar3) {
    local_10 = (string *)CPlaylist::getEntry(*(int *)(this + 0x1c30));
    if (local_10 != (string *)0x0) {
      ppCVar2 = (CTrackInfo **)CTrackInfo::getObjectID();
      CPlaylist::getEntry((string *)param_1,ppCVar2,&local_14);
      if (local_14 == 0) {
        if (fbPrettyFunction == '\0') {
          CTrackInfo::getObjectID();
          uVar1 = std::string::c_str();
          implFBLog(0,3,"updateCurrentPlaylistMetadata",0xb56,&DAT_00161158,"no match for %s",uVar1)
          ;
        }
        else {
          CTrackInfo::getObjectID();
          uVar1 = std::string::c_str();
          implFBLog(0,3,"void CSimAuxiliaryInput::updateCurrentPlaylistMetadata(CPlaylist*)",0xb56,
                    &DAT_00161158,"no match for %s",uVar1);
        }
      }
      else {
        CTrackInfo::getTitle();
        CTrackInfo::setTitle(local_10);
        CTrackInfo::getTitleID();
        CTrackInfo::setTitleID(local_10);
        CTrackInfo::getArtist();
        CTrackInfo::setArtist(local_10);
        CTrackInfo::getArtistID();
        CTrackInfo::setArtistID(local_10);
        CTrackInfo::getAlbum();
        CTrackInfo::setAlbum(local_10);
        CTrackInfo::getAlbumID();
        CTrackInfo::setAlbumID(local_10);
        CTrackInfo::getGenre();
        CTrackInfo::setGenre(local_10);
        CTrackInfo::getGenreID();
        CTrackInfo::setGenreID(local_10);
        CTrackInfo::getComposer();
        CTrackInfo::setComposer(local_10);
        CTrackInfo::getComposerID();
        CTrackInfo::setComposerID(local_10);
        CTrackInfo::getAudioFileAttributes();
        CTrackInfo::setAudioFileAttributes((ulong)local_10);
        CTrackInfo::getAudioType();
        CTrackInfo::setAudioType((uint)local_10);
        CTrackInfo::getFilename();
        CTrackInfo::setFilename(local_10);
      }
    }
    local_c = local_c + 1;
  }
  if (fbPrettyFunction == '\0') {
    implFBLog(0,4,"updateCurrentPlaylistMetadata",0xb6c,&DAT_00161158,"done updating media files",
              uVar1);
  }
  else {
    implFBLog(0,4,"void CSimAuxiliaryInput::updateCurrentPlaylistMetadata(CPlaylist*)",0xb6c,
              &DAT_00161158,"done updating media files",uVar1);
  }
  (**(code **)(*gContentManager + 0x84))(gContentManager,1);
  return;
}

 (GhidraScript)  
