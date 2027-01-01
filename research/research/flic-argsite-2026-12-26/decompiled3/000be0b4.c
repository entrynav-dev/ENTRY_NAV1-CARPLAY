===== FUNCTION @ 000be0b4 ===== (GhidraScript)  

/* CSimAuxiliaryInput::MMOnNewPosition(long) */

void __thiscall CSimAuxiliaryInput::MMOnNewPosition(CSimAuxiliaryInput *this,long param_1)

{
  uint uVar1;
  undefined4 local_18;
  undefined4 local_14;
  
  if (DAT_00197970 != '\0') {
    DAT_00197970 = '\0';
    local_14 = dlt_uptime();
    local_18 = 0;
    computeCpuUsage(&local_18);
    if (fbPrettyFunction == '\0') {
      implFBLog(gKpiContext,4,"MMOnNewPosition",0x3f7,&DAT_00161158,
                "%lu ICE1_START - USB LUM playback %lu used %d jiffies",local_14,local_14,local_18);
    }
    else {
      implFBLog(gKpiContext,4,"void CSimAuxiliaryInput::MMOnNewPosition(long int)",0x3f7,
                &DAT_00161158,"%lu ICE1_START - USB LUM playback %lu used %d jiffies",local_14,
                local_14,local_18);
    }
    bootwart_step_reached(0xc);
  }
  if (fbPrettyFunction == '\0') {
    implFBLog(0,6,"MMOnNewPosition",0x3fa,&DAT_00161158,"position  = %ld",param_1);
  }
  else {
    implFBLog(0,6,"void CSimAuxiliaryInput::MMOnNewPosition(long int)",0x3fa,&DAT_00161158,
              "position  = %ld",param_1);
  }
  uVar1 = castTo<unsigned_int,long>(param_1);
  CStbAuxiliaryInput::CAuxIn_TrackTime::setCurrentTrackTime
            ((CAuxIn_TrackTime *)(this + 0x1288),uVar1);
  CStbAuxiliaryInput::CAuxIn_TrackTime::statusPosX((CAuxIn_TrackTime *)(this + 0x1288),0,1,0xffff);
  return;
}

 (GhidraScript)  
