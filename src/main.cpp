#include <iostream>
#include "dsa/Stack.h"
#include "dsa/HashTable.h"
using namespace std;

int main()
{
    Stack<int> s;
    s.push(1);
    s.push(2);
    s.push(3);
    int a = s.pop();
    int b = s.pop();
    int c = s.pop();
    cout << a << b << c << "\n";

    HashTable<int> h(2);
    h.put("apple", 1);
    h.put("banana", 2);
    h.put("cherry", 3);
    cout << *h.get("apple") << *h.get("banana") << *h.get("cherry") << "\n";
    h.remove("banana");
    cout << (h.get("banana") == nullptr ? "gone" : "still here") << "\n";
}