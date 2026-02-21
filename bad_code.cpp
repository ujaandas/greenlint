// bad_code_simple.cpp (No includes, just raw logic)
void processData(int n) {
  int sum = 0;
  for (int i = 0; i < n; i++) {
    for (int j = 0; j < 10; j++) {
      sum += i + j;
    }
  }
}