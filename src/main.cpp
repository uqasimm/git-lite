#include <iostream>
#include "dsa/HashTable.h"
#include "core/Commit.h"
using namespace std;

int main()
{
    HashTable<Commit> commits;

    Commit c;
    c.message = "first commit";
    c.timestamp = time(nullptr);
    c.parentId = "";
    c.snapshot.push_back({"a.txt", hashContent("hello")});
    c.id = makeCommitId(c.message, c.timestamp, c.parentId, c.snapshot);

    commits.put(c.id, c);

    Commit *found = commits.get(c.id);
    if (found)
        printCommit(*found);
    else
        cout << "not found\n";
}