#pragma once
#include <string>
#include <vector>
#include <ctime>
#include <iostream>
#include "Hash.h"
using namespace std;

struct FileEntry
{
    string path;
    string contentId;
};

struct Commit
{
    string id;
    string message;
    long long timestamp;
    string parentId;
    vector<FileEntry> snapshot;
};

inline string makeCommitId(const string &message, long long timestamp,
                           const string &parentId, const vector<FileEntry> &snapshot)
{
    string data = message + to_string(timestamp) + parentId;
    for (const FileEntry &f : snapshot)
        data += f.path + f.contentId;
    return hashContent(data);
}

inline void printCommit(const Commit &c)
{
    time_t t = (time_t)c.timestamp;
    cout << "commit " << c.id << "\n";
    cout << "date:   " << ctime(&t);
    cout << "parent: " << (c.parentId.empty() ? "none" : c.parentId) << "\n";
    cout << "msg:    " << c.message << "\n";
    for (const FileEntry &f : c.snapshot)
        cout << "  " << f.path << " -> " << f.contentId << "\n";
}