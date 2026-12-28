#pragma once
#include <stdexcept>
using namespace std;

template <typename T>
class Stack
{
    struct Node
    {
        T data;
        Node *next;
    };
    Node *top_ = nullptr;
    int size_ = 0;

public:
    Stack() = default;
    Stack(const Stack &) = delete;
    Stack &operator=(const Stack &) = delete;
    ~Stack()
    {
        while (!empty())
            pop();
    }

    void push(const T &v)
    {
        top_ = new Node{v, top_};
        size_++;
    }

    T pop()
    {
        if (empty())
            throw runtime_error("stack is empty");
        Node *n = top_;
        T v = n->data;
        top_ = n->next;
        delete n;
        size_--;
        return v;
    }

    const T &peek() const
    {
        if (empty())
            throw runtime_error("stack is empty");
        return top_->data;
    }

    bool empty() const { return top_ == nullptr; }
    int size() const { return size_; }
};