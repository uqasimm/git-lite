#pragma once
#include <string>
#include <vector>
using namespace std;

template <typename V>
class HashTable
{
    struct Node
    {
        string key;
        V value;
        Node *next;
    };
    Node **buckets_;
    int cap_;
    int size_ = 0;

    int hash(const string &k) const
    {
        unsigned long h = 5381;
        for (char c : k)
            h = h * 33 + (unsigned char)c;
        return (int)(h % cap_);
    }

public:
    HashTable(int cap = 101) : cap_(cap) { buckets_ = new Node *[cap_](); }
    HashTable(const HashTable &) = delete;
    HashTable &operator=(const HashTable &) = delete;
    ~HashTable()
    {
        clear();
        delete[] buckets_;
    }

    void put(const string &key, const V &value)
    {
        int i = hash(key);
        for (Node *n = buckets_[i]; n; n = n->next)
            if (n->key == key)
            {
                n->value = value;
                return;
            }
        buckets_[i] = new Node{key, value, buckets_[i]};
        size_++;
    }

    V *get(const string &key)
    {
        for (Node *n = buckets_[hash(key)]; n; n = n->next)
            if (n->key == key)
                return &n->value;
        return nullptr;
    }

    bool contains(const string &key) { return get(key) != nullptr; }

    bool remove(const string &key)
    {
        int i = hash(key);
        Node *prev = nullptr;
        for (Node *n = buckets_[i]; n; prev = n, n = n->next)
        {
            if (n->key == key)
            {
                if (prev)
                    prev->next = n->next;
                else
                    buckets_[i] = n->next;
                delete n;
                size_--;
                return true;
            }
        }
        return false;
    }

    vector<string> keys() const
    {
        vector<string> out;
        for (int i = 0; i < cap_; i++)
            for (Node *n = buckets_[i]; n; n = n->next)
                out.push_back(n->key);
        return out;
    }

    int size() const { return size_; }

    void clear()
    {
        for (int i = 0; i < cap_; i++)
        {
            Node *n = buckets_[i];
            while (n)
            {
                Node *nx = n->next;
                delete n;
                n = nx;
            }
            buckets_[i] = nullptr;
        }
        size_ = 0;
    }
};