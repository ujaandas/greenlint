#include <iostream>
#include <vector>

// ENERGY ANTI-PATTERN: Pass-by-Value (Copying a large vector every call)
void processData(std::vector<int> data) {
    int sum = 0;
    // ENERGY ANTI-PATTERN: O(n^2) logic on a C-array 
    // (Imagine this grows; we're re-scanning for no reason)
    int arr[5] = {1, 2, 3, 4, 5}; 
    for (int i = 0; i < data.size(); i++) {
        for (int j = 0; j < 5; j++) {
            sum += data[i] + arr[j];
        }
    }
    std::cout << sum << std::endl;
}

int main() {
    std::vector<int> myData(1000, 1);
    processData(myData);
    return 0;
}