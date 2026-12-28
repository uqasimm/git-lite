#pragma once
#include <string>
#include <sstream>
#include <iomanip>
using namespace std;

inline string hashContent(const string &data)
{
    unsigned long long h = 14695981039346656037ULL;
    for (unsigned char c : data)
    {
        h ^= c;
        h *= 1099511628211ULL;
    }
    stringstream ss;
    ss << hex << setw(16) << setfill('0') << h;
    return ss.str();
}