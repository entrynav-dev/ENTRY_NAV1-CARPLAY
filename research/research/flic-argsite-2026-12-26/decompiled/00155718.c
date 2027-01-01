===== FUNCTION @ 00155718 ===== (GhidraScript)  

/* WARNING: Unknown calling convention -- yet parameter storage is locked */
/* std::string std::TEMPNAMEPLACEHOLDERVALUE(char const*, std::string const&) */

char * std::operator+(char *param_1,string *param_2)

{
  char_traits<char>::length((char *)param_2);
  std::string::string((string *)param_1);
  std::string::size();
  std::string::reserve((uint)param_1);
  std::string::append(param_1,(uint)param_2);
  std::string::append((string *)param_1);
  return param_1;
}

 (GhidraScript)  
